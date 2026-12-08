import hashlib
import json
from pathlib import Path
import sys


def join(output_dir):
    case_dir = Path(__file__).resolve().parent
    manifest = json.loads((case_dir / "manifest.json").read_bytes())
    output_dir.mkdir(parents=True, exist_ok=True)
    for video in manifest["videos"]:
        digest = hashlib.sha256()
        output = output_dir / video["name"]
        temporary = output.with_suffix(".tmp")
        size = 0
        try:
            with temporary.open("wb") as stream:
                for part in video["parts"]:
                    contents = (case_dir / part["path"]).read_bytes()
                    if len(contents) != part["bytes"] or hashlib.sha256(contents).hexdigest() != part["sha256"]:
                        raise ValueError(f"Part verification failed for {part['path']}")
                    digest.update(contents)
                    size += stream.write(contents)
            if size != video["bytes"] or digest.hexdigest() != video["sha256"]:
                raise ValueError(f"Original SHA256 or size did not match for {video['name']}")
            temporary.replace(output)
        finally:
            temporary.unlink(missing_ok=True)
        print(f"SHA256 verified for {output.name}: {digest.hexdigest()}")


if __name__ == "__main__":
    join(Path(sys.argv[1]))
