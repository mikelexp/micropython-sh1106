# MicroPython SH1106

An I2C driver for SH1106-based 128×64 OLED displays for MicroPython (RP2040 / Raspberry Pi Pico).

Inherits from `framebuf.FrameBuffer`, so all standard MicroPython drawing primitives work out of the box.

## Features

- **FrameBuffer-based**: Use `text`, `pixel`, `line`, `rect`, `fill`, `blit`, and all other built-in drawing methods directly.
- **Page-mode flush**: `show()` writes the full buffer to the display efficiently using the SH1106's page addressing mode.
- **Brightness control**: 10-step contrast curve via `brightness(level)`.
- **Scaled text**: `text_size()` renders the built-in 8×8 font at integer scale factors.
- **Bitmap blitting**: `draw_bitmap()` blits MONO_HLSB bitmap data onto the buffer.

## Installation

### Using mip (MicroPython 1.19.1+)

```python
import mip
mip.install("github:mikelexp/micropython-sh1106")
```

Or manually copy `sh1106.py` to the `lib/` folder on your device.

## Quick Start

```python
from machine import I2C, Pin
from sh1106 import SH1106

i2c = I2C(0, sda=Pin(12), scl=Pin(13), freq=400_000)
oled = SH1106(i2c)

oled.fill(0)
oled.text("Hello!", 0, 0)
oled.show()
```

## API Reference

### `SH1106(i2c, addr=0x3C, width=128, height=64, rotate=0)`

| Parameter | Type        | Default | Description |
|-----------|-------------|---------|-------------|
| `i2c`     | machine.I2C | —       | Configured I2C bus |
| `addr`    | int         | `0x3C`  | I2C address of the display |
| `width`   | int         | `128`   | Display width in pixels |
| `height`  | int         | `64`    | Display height in pixels |
| `rotate`  | int         | `0`     | Reserved for future rotation support |

### Methods

- **`show()`** — Flush the FrameBuffer to the display.
- **`brightness(level)`** — Set brightness from `1` (min) to `10` (max).
- **`text_size(string, x, y, size=1, color=1)`** — Draw text scaled by `size`. `size=1` uses the native 8×8 font.
- **`draw_bitmap(data, x, y, w, h, color=1)`** — Blit a `MONO_HLSB` bitmap buffer onto the display.
- All `framebuf.FrameBuffer` methods: `text`, `pixel`, `line`, `hline`, `vline`, `rect`, `fill_rect`, `fill`, `blit`, etc.

## Notes

The SH1106 controller has an internal 132×64 RAM. This driver writes 128 pixels per page starting at column 0, which is correct for standard 128×64 modules. If your display shows a 2-pixel horizontal offset, adjust the lower column address in `show()` from `0x00` to `0x02`.

## License

MIT License — see [LICENSE](LICENSE).
