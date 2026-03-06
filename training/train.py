import os, json, logging, argparse
from dataclasses import dataclass, field
from typing import Optional
from pathlib import Path
import torch, yaml
from datasets import Dataset
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
from peft import LoraConfig, TaskType, get_peft_model, prepare_model_for_kbit_training
from trl import SFTTrainer, SFTConfig

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

@dataclass
class Config:
    base_model: str = "Qwen/Qwen2.5-Coder-7B-Instruct"
    output_dir: str = "./lumen-checkpoints"
    hub_model_id: Optional[str] = "alxstuff/Lumen-7b-v2"
    dataset_path: str = "./data/lumen_dataset.jsonl"
    max_seq_length: int = 2048
    lora_r: int = 32
    lora_alpha: int = 64
    lora_dropout: float = 0.05
    lora_target_modules: list = field(default_factory=lambda: ["q_proj","k_proj","v_proj","o_proj","gate_proj","up_proj","down_proj"])
    num_epochs: int = 3
    per_device_train_batch_size: int = 1
    gradient_accumulation_steps: int = 16
    learning_rate: float = 2e-4
    warmup_ratio: float = 0.05
    lr_scheduler_type: str = "cosine"
    save_steps: int = 500
    logging_steps: int = 10
    use_4bit: bool = True
    bnb_4bit_compute_dtype: str = "bfloat16"
    push_to_hub: bool = True
    hf_token: Optional[str] = None

def load_config(path):
    c = Config()
    if Path(path).exists():
        with open(path) as f:
            for k, v in yaml.safe_load(f).items():
                if hasattr(c, k): setattr(c, k, v)
    return c

SYSTEM = "You are Lumen, an agentic AI coding assistant built by Alexander (TheAlxLabs). You run inside Conductor. You have tools: run_shell, read_file, write_file, conductor_plugin. Think step-by-step. Use tools to verify."

def train(config):
    os.makedirs(config.output_dir, exist_ok=True)
    token = config.hf_token or os.environ.get("HF_TOKEN")

    bnb = BitsAndBytesConfig(
        load_in_4bit=True, bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=torch.bfloat16, bnb_4bit_use_double_quant=True
    ) if config.use_4bit else None

    model = AutoModelForCausalLM.from_pretrained(
        config.base_model, quantization_config=bnb,
        device_map="auto", trust_remote_code=True, token=token
    )
    tokenizer = AutoTokenizer.from_pretrained(
        config.base_model, trust_remote_code=True, padding_side="right", token=token
    )
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    if config.use_4bit:
        model = prepare_model_for_kbit_training(model)

    model = get_peft_model(model, LoraConfig(
        task_type=TaskType.CAUSAL_LM, r=config.lora_r, lora_alpha=config.lora_alpha,
        lora_dropout=config.lora_dropout, target_modules=config.lora_target_modules,
        bias="none", inference_mode=False
    ))
    model.print_trainable_parameters()

    examples = []
    with open(config.dataset_path) as f:
        for line in f:
            if line.strip(): examples.append(json.loads(line))

    def apply_template(ex):
        msgs = ex["messages"]
        if msgs[0]["role"] != "system":
            msgs = [{"role": "system", "content": SYSTEM}] + msgs
        return {"text": tokenizer.apply_chat_template(msgs, tokenize=False, add_generation_prompt=False)}

    dataset = Dataset.from_list(examples).map(apply_template, remove_columns=["messages"])
    split = dataset.train_test_split(test_size=0.1, seed=42)

    trainer = SFTTrainer(
        model=model, tokenizer=tokenizer,
        args=SFTConfig(
            output_dir=config.output_dir, num_train_epochs=config.num_epochs,
            per_device_train_batch_size=config.per_device_train_batch_size,
            per_device_eval_batch_size=config.per_device_train_batch_size,
            gradient_accumulation_steps=config.gradient_accumulation_steps,
            learning_rate=config.learning_rate, warmup_ratio=config.warmup_ratio,
            lr_scheduler_type=config.lr_scheduler_type, bf16=True, fp16=False,
            logging_steps=config.logging_steps, save_steps=config.save_steps,
            eval_strategy="steps", eval_steps=config.save_steps,
            save_total_limit=1, load_best_model_at_end=True,
            push_to_hub=config.push_to_hub, hub_model_id=config.hub_model_id,
            hub_token=token, max_seq_length=config.max_seq_length,
            dataset_text_field="text", packing=True,
        ),
        train_dataset=split["train"], eval_dataset=split["test"],
    )

    logger.info("Starting training...")
    trainer.train()
    trainer.save_model(f"{config.output_dir}/final")
    tokenizer.save_pretrained(f"{config.output_dir}/final")
    if config.push_to_hub:
        trainer.push_to_hub()
    logger.info("Done.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="config.yaml")
    args = parser.parse_args()
    train(load_config(args.config))
