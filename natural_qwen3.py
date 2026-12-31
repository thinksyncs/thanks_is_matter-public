"""Single-message retest with a fixed calculator/copy system instruction."""
import hashlib
from itertools import islice
import json
from pathlib import Path
import sys

from natural_qwen import run

SYSTEM = ("For arithmetic, return only the integer result. For a copy request, "
          "return only the enclosed text exactly, excluding the enclosing "
          "brackets or quotation marks. Never add explanations or formatting.")
SHA = "3605803b982cb64aead44f6c1b2ae36e3acdb41d8e46c8a94c6533bc4c67e597"
STOP = (151643, 151645)


def main(filename):
    import llama_cpp
    with Path(filename).open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != SHA:
            raise ValueError("Unexpected model file")
    llm = llama_cpp.Llama(model_path=filename, n_ctx=512, n_batch=256, n_threads=4,
                          n_gpu_layers=0, verbose=False, flash_attn=False)

    def generate(messages):
        assert len(messages) == 1 and messages[0]["role"] == "user"
        text = ("<|im_start|>system\n" + SYSTEM + "<|im_end|>\n"
                "<|im_start|>user\n" + messages[0]["content"] +
                "<|im_end|>\n<|im_start|>assistant\n")
        ids = llm.tokenize(text.encode(), add_bos=False, special=True)
        llm.reset()
        if hasattr(llm._ctx, "kv_cache_clear"):
            llm._ctx.kv_cache_clear()
        else:
            llama_cpp.llama_memory_clear(llama_cpp.llama_get_memory(llm._ctx.ctx), True)
        new = []
        for token in islice(llm.generate(ids, temp=0.0, repeat_penalty=1.0), 32):
            new.append(int(token))
            if new[-1] in STOP:
                break
        reply = llm.detokenize(new[:-1] if new[-1] in STOP else new).decode("utf-8", "replace")
        return dict(prompt_ids=ids, new_ids=new, answer=reply)

    metadata = dict(model="unsloth/Qwen3-4B-Instruct-2507-GGUF",
                    revision="a06e946bb6b655725eafa393f4a9745d460374c9",
                    weights="Qwen3-4B-Instruct-2507-Q4_K_M.gguf",
                    model_sha256=SHA, system=SYSTEM, llama_cpp=llama_cpp.__version__,
                    greedy=True, max_new_tokens=32, eos_token_ids=STOP, threads=4)
    print(json.dumps(run(generate, metadata), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main(sys.argv[1])
