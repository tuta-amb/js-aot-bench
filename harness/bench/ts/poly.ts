class Vec { constructor(public x: number, public y: number, public z: number) {}
  add(o: Vec): Vec { return new Vec(this.x + o.x, this.y + o.y, this.z + o.z); }
  sub(o: Vec): Vec { return new Vec(this.x - o.x, this.y - o.y, this.z - o.z); }
  mul(k: number): Vec { return new Vec(this.x * k, this.y * k, this.z * k); }
  dot(o: Vec): number { return this.x * o.x + this.y * o.y + this.z * o.z; }
  norm(): Vec { const l = Math.sqrt(this.dot(this)); return new Vec(this.x / l, this.y / l, this.z / l); } }
abstract class Shape { abstract hit(o: Vec, d: Vec): number; abstract normal(p: Vec): Vec; constructor(public shade: number) {} }
class Sphere extends Shape { constructor(public c: Vec, public r: number, s: number) { super(s); }
  hit(o: Vec, d: Vec): number { const oc = o.sub(this.c); const b = oc.dot(d), c = oc.dot(oc) - this.r * this.r; const disc = b * b - c; if (disc < 0) return -1; const t = -b - Math.sqrt(disc); return t > 1e-4 ? t : -1; }
  normal(p: Vec): Vec { return p.sub(this.c).norm(); } }
class Plane extends Shape { constructor(public y: number, s: number) { super(s); }
  hit(o: Vec, d: Vec): number { if (Math.abs(d.y) < 1e-9) return -1; const t = (this.y - o.y) / d.y; return t > 1e-4 ? t : -1; }
  normal(_p: Vec): Vec { return new Vec(0, 1, 0); } }
const shapes: Shape[] = [new Plane(-1, 0.5), new Sphere(new Vec(0, 0, 5), 1, 0.9), new Sphere(new Vec(2, 0.5, 6), 1.5, 0.7), new Sphere(new Vec(-2.5, 0, 4), 1, 0.8)];
const light = new Vec(-1, 2, -1).norm();
const W = 1800, H = 1200; let sum = 0;
const eye = new Vec(0, 0, 0);
for (let py = 0; py < H; py++) for (let px = 0; px < W; px++) {
  const d = new Vec((px - W / 2) / H, -(py - H / 2) / H, 1).norm();
  let best = 1e30, bs: Shape | null = null;
  for (const s of shapes) { const t = s.hit(eye, d); if (t > 0 && t < best) { best = t; bs = s; } }
  if (bs) { const p = eye.add(d.mul(best)); const n = bs.normal(p); const l = Math.max(0, n.dot(light)); let sh = 1;
    for (const s of shapes) if (s !== bs && s.hit(p, light) > 0) { sh = 0.3; break; }
    sum += Math.floor(255 * bs.shade * (0.2 + 0.8 * l * sh)); }
}
console.log(sum);
