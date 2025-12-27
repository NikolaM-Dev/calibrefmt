# Calibre Format (calibrefmt)

Normalize timestamps and normalize quotes in Calibre export files.

## 📑 Table of Contents

- [Calibre Format (calibrefmt)](#calibre-format-calibrefmt)
	- [📑 Table of Contents](#-table-of-contents)
	- [⚙️ Installation](#️-installation)
	- [🪄 Usage](#-usage)
	- [🆘 Help](#-help)
	- [💡 Examples](#-examples)

## ⚙️ Installation

Install the `calibrefmt` CLI using `just` (see the `install` recipe in `Justfile`):

```bash
just install
```

If you don't use `just`, open `Justfile` and run the same steps manually.

## 🪄 Usage

Run the `calibrefmt` command on a Calibre export file. Use `--dry-run` to preview changes without modifying files:

```bash
calibrefmt [input_file]
calibrefmt [input_file] --dry-run
```

## 🆘 Help

For more options and usage details:

```bash
calibrefmt --help
```

## 💡 Examples

See [Examples](./docs/examples/README.md) for example inputs and expected outputs.
