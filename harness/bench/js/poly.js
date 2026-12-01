class Vec {
    x;
    y;
    z;
    constructor(x, y, z){
        this.x = x;
        this.y = y;
        this.z = z;
    }
    add(o) {
        return new Vec(this.x + o.x, this.y + o.y, this.z + o.z);
    }
    sub(o) {
        return new Vec(this.x - o.x, this.y - o.y, this.z - o.z);
    }
    mul(k) {
        return new Vec(this.x * k, this.y * k, this.z * k);
    }
    dot(o) {
        return this.x * o.x + this.y * o.y + this.z * o.z;
    }
    norm() {
        const l = Math.sqrt(this.dot(this));
        return new Vec(this.x / l, this.y / l, this.z / l);
    }
}
class Shape {
    shade;
    constructor(shade){
        this.shade = shade;
    }
}
class Sphere extends Shape {
    c;
    r;
    constructor(c, r, s){
        super(s), this.c = c, this.r = r;
    }
    hit(o, d) {
        const oc = o.sub(this.c);
        const b = oc.dot(d), c = oc.dot(oc) - this.r * this.r;
        const disc = b * b - c;
        if (disc < 0) return -1;
        const t = -b - Math.sqrt(disc);
        return t > 1e-4 ? t : -1;
    }
    normal(p) {
        return p.sub(this.c).norm();
    }
}
class Plane extends Shape {
    y;
    constructor(y, s){
        super(s), this.y = y;
    }
    hit(o, d) {
        if (Math.abs(d.y) < 1e-9) return -1;
        const t = (this.y - o.y) / d.y;
        return t > 1e-4 ? t : -1;
    }
    normal(_p) {
        return new Vec(0, 1, 0);
    }
}
const shapes = [
    new Plane(-1, 0.5),
    new Sphere(new Vec(0, 0, 5), 1, 0.9),
    new Sphere(new Vec(2, 0.5, 6), 1.5, 0.7),
    new Sphere(new Vec(-2.5, 0, 4), 1, 0.8)
];
const light = new Vec(-1, 2, -1).norm();
const W = 1800, H = 1200;
let sum = 0;
const eye = new Vec(0, 0, 0);
for(let py = 0; py < H; py++)for(let px = 0; px < W; px++){
    const d = new Vec((px - W / 2) / H, -(py - H / 2) / H, 1).norm();
    let best = 1e30, bs = null;
    for (const s of shapes){
        const t = s.hit(eye, d);
        if (t > 0 && t < best) {
            best = t;
            bs = s;
        }
    }
    if (bs) {
        const p = eye.add(d.mul(best));
        const n = bs.normal(p);
        const l = Math.max(0, n.dot(light));
        let sh = 1;
        for (const s of shapes)if (s !== bs && s.hit(p, light) > 0) {
            sh = 0.3;
            break;
        }
        sum += Math.floor(255 * bs.shade * (0.2 + 0.8 * l * sh));
    }
}
console.log(sum);
