# Examples

Quick examples showing how to preview changes and apply them.

- Preview changes on the terminal (no files modified):

```bash
calibrefmt input.md --dry-run
```

- Save the preview to a new file:

```bash
calibrefmt input.md --dry-run > output.md
```

- Apply changes in place (overwrites `input.md`):

```bash
calibrefmt input.md
```

See `../input.md` and `../output.md` in this directory for sample files.
