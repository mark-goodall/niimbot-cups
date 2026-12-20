// Encode a PBM with niimbluelib (D110: printDirection "left", 96-dot head) and print packet hex, one per line.
const fs = require("fs");
const { ImageEncoder, PacketGenerator, PageColorType } = require(process.env.NIIMBLUELIB + "/dist/cjs");

const data = fs.readFileSync(process.argv[2], "latin1");
const [, w, h, bits] = data.match(/^P1\s+(\d+)\s+(\d+)\s+([01\s]+)$/);
const px = bits.replace(/\s/g, "");
const src = {
  width: +w,
  height: +h,
  getPixelColor(x, y, dir) {
    // same index mapping as CanvasImageSource for "left"
    let idx = y * this.width + x;
    if (dir === "left") idx = (this.height - 1 - x) * this.width + y;
    return px[idx] === "1" ? 0x000000 : 0xffffff;
  },
};
const img = ImageEncoder.encode(src, PageColorType.SingleColor, "left");
const pkts = [PacketGenerator.setPageSize4b(img.rows, img.cols),
  ...PacketGenerator.writeImageData(img, { printheadPixels: 96, noIndexPacket: true })];
for (const p of pkts) console.log(Buffer.from(p.toBytes()).toString("hex"));
