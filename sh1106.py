# MicroPython SH1106 OLED Driver
# I2C driver for SH1106-based 128x64 OLED displays, built on FrameBuffer.
#
# MIT License
# Copyright (c) 2024 Miguel Scaramozzino

import framebuf
import time

# SH1106 command set
SET_CONTRAST        = 0x81
SET_ENTIRE_ON       = 0xA4
SET_NORM_INV        = 0xA6
SET_DISP            = 0xAE
SET_MEM_ADDR        = 0x20
SET_COL_ADDR        = 0x21
SET_PAGE_ADDR       = 0x22
SET_DISP_START_LINE = 0x40
SET_SEG_REMAP       = 0xA0
SET_MUX_RATIO       = 0xA8
SET_COM_OUT_DIR     = 0xC0
SET_DISP_OFFSET     = 0xD3
SET_COM_PIN_CFG     = 0xDA
SET_DISP_CLK_DIV    = 0xD5
SET_PRECHARGE       = 0xD9
SET_VCOM_DESEL      = 0xDB
SET_CHARGE_PUMP     = 0x8D


class SH1106(framebuf.FrameBuffer):
    """
    I2C driver for SH1106-based 128x64 OLED displays.

    Inherits from FrameBuffer — use standard FrameBuffer drawing methods
    (text, pixel, line, rect, fill, blit, …) then call show() to flush.

    Parameters
    ----------
    i2c    : machine.I2C  — configured I2C bus
    addr   : int          — I2C address (default 0x3C)
    width  : int          — display width in pixels (default 128)
    height : int          — display height in pixels (default 64)
    rotate : int          — reserved for future rotation support (default 0)
    """

    def __init__(self, i2c, addr=0x3C, width=128, height=64, rotate=0):
        self.i2c = i2c
        self.addr = addr
        self.width = width
        self.height = height
        self.rotate = rotate
        self.buffer = bytearray(self.width * self.height // 8)
        super().__init__(self.buffer, self.width, self.height, framebuf.MONO_VLSB)
        self.init_display()

    def write_cmd(self, cmd):
        self.i2c.writeto(self.addr, bytearray([0x00, cmd]))

    def init_display(self):
        for cmd in (
            SET_DISP | 0x00,            # display off
            SET_DISP_CLK_DIV, 0x80,
            SET_MUX_RATIO, self.height - 1,
            SET_DISP_OFFSET, 0x00,
            SET_DISP_START_LINE | 0x00,
            SET_CHARGE_PUMP, 0x14,
            SET_SEG_REMAP | 0x01,       # column remap
            SET_COM_OUT_DIR | 0x08,     # COM scan direction
            SET_COM_PIN_CFG, 0x12,
            SET_CONTRAST, 0xCF,
            SET_PRECHARGE, 0xF1,
            SET_VCOM_DESEL, 0x40,
            SET_ENTIRE_ON,
            SET_NORM_INV,
            SET_DISP | 0x01,            # display on
        ):
            self.write_cmd(cmd)
        self.fill(0)
        self.show()

    def show(self):
        """Flush the FrameBuffer to the display (page-by-page write)."""
        # SH1106 internal RAM is 132 px wide; we write 128 px starting at col 0.
        for page in range(8):
            self.write_cmd(0xB0 | page)  # page address
            self.write_cmd(0x00)          # lower column address
            self.write_cmd(0x10)          # higher column address
            start = page * self.width
            self.i2c.writeto(self.addr, b'\x40' + self.buffer[start:start + self.width])

    def brightness(self, level):
        """Set display brightness, 1 (min) to 10 (max)."""
        level = max(1, min(10, level))
        contrast_map = [5, 20, 45, 70, 100, 130, 165, 200, 230, 255]
        pre_map      = [0x11, 0x22, 0x33, 0x44, 0x55, 0x77, 0x99, 0xBB, 0xDD, 0xF1]
        self.write_cmd(SET_CONTRAST)
        self.write_cmd(contrast_map[level - 1])
        self.write_cmd(SET_PRECHARGE)
        self.write_cmd(pre_map[level - 1])

    def text_size(self, string, x, y, size=1, color=1):
        """Draw scaled text. size=1 uses the native 8x8 font; size>1 scales up."""
        if size <= 1:
            self.text(string, x, y, color)
            return
        for i, char in enumerate(string):
            char_buf = bytearray(8)
            fb = framebuf.FrameBuffer(char_buf, 8, 8, framebuf.MONO_VLSB)
            fb.text(char, 0, 0, 1)
            for cx in range(8):
                for cy in range(8):
                    if fb.pixel(cx, cy):
                        self.fill_rect(
                            x + (i * 8 * size) + (cx * size),
                            y + (cy * size),
                            size, size, color
                        )

    def draw_bitmap(self, data, x, y, w, h, color=1):
        """Blit a MONO_HLSB bitmap onto the display buffer."""
        fb = framebuf.FrameBuffer(data, w, h, framebuf.MONO_HLSB)
        self.blit(fb, x, y, color)
