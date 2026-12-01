let s = "";
for (let i = 0; i < 200000; i++) s += "item" + i + ",";
const parts: string[] = s.split(",");
const m = new Map<string, number>();
for (const p of parts) { const k = p.slice(0, 5); m.set(k, (m.get(k) || 0) + 1); }
let cnt = 0;
const re = /item(\d+)7,/g;
let mm: RegExpExecArray | null;
while ((mm = re.exec(s)) !== null) cnt++;
let up = 0;
for (let i = 0; i < 100000; i++) up += ("abc" + i).toUpperCase().length;
console.log(parts.length + " " + m.size + " " + cnt + " " + up);
