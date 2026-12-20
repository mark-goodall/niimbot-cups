#!/usr/bin/env python3
"""Print like glabels does: GtkPrintOperation with a custom paper size equal to the
label template, full page, points, portrait. Draws a frame, a top-left square and text.

usage: xvfb-run python3 gtk_print.py PRINTER LENGTH_MM WIDTH_MM [copies [pages]]
"""
import sys

import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk  # noqa: E402

printer, length, width = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
copies = int(sys.argv[4]) if len(sys.argv) > 4 else 1
pages = int(sys.argv[5]) if len(sys.argv) > 5 else 1
PT = 72 / 25.4

op = Gtk.PrintOperation()
op.set_use_full_page(True)
op.set_unit(Gtk.Unit.POINTS)
op.set_n_pages(pages)
psize = Gtk.PaperSize.new_custom("Other", "Other", length * PT, width * PT, Gtk.Unit.POINTS)
su = Gtk.PageSetup()
su.set_paper_size(psize)
op.set_default_page_setup(su)
settings = Gtk.PrintSettings()
settings.set_printer(printer)
settings.set_n_copies(copies)
op.set_print_settings(settings)


def draw_page(op, ctx, n):
    cr = ctx.get_cairo_context()
    w, h = length * PT, width * PT
    cr.set_source_rgb(0, 0, 0)
    cr.set_line_width(0.3 * PT)
    cr.rectangle(0.5 * PT, 1.75 * PT, w - 1 * PT, h - 3.5 * PT)
    cr.stroke()
    cr.rectangle(1.2 * PT, 2.4 * PT, 2.5 * PT, 2.5 * PT)
    cr.fill()
    cr.select_font_face("DejaVu Sans")
    cr.set_font_size(8)
    cr.move_to(5 * PT, h / 2 + 3)
    cr.show_text(f"GTK {length:g}x{width:g} p{n + 1}")


op.connect("draw-page", draw_page)
res = op.run(Gtk.PrintOperationAction.PRINT, None)
print("result", res)
