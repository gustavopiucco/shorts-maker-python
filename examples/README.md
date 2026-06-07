# Examples

## CPU run

```bash
bash examples/run_pipeline_cpu.sh /path/to/video.mp4
```

## GPU run (CUDA when available)

```bash
bash examples/run_pipeline_gpu.sh /path/to/video.mp4
```

If CUDA is not available (for example on macOS), this script automatically falls back to:

- `--whisper-device auto`
- `--compute-type int8`

## Direct CLI usage

```bash
python shorts_maker.py /path/to/video.mp4 --help
```
