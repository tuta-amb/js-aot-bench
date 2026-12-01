interface Rec { id: number; name: string; group: string; score: number; tags: string[]; }
const N = 150000; const recs: Rec[] = [];
let seed = 12345; function rnd(): number { seed = (seed * 1103515245 + 12345) % 2147483648; return seed / 2147483648; }
for (let i = 0; i < N; i++) recs.push({ id: i, name: "user" + i, group: "g" + Math.floor(rnd() * 500), score: Math.floor(rnd() * 10000), tags: ["a" + (i % 7), "b" + (i % 13)] });
const groups = new Map<string, Rec[]>();
for (const r of recs) { let a = groups.get(r.group); if (!a) { a = []; groups.set(r.group, a); } a.push(r); }
const agg = Array.from(groups.entries()).map(([g, rs]) => ({ g, n: rs.length, avg: rs.reduce((a, r) => a + r.score, 0) / rs.length }));
agg.sort((a, b) => b.avg - a.avg || (a.g < b.g ? -1 : 1));
const js = JSON.stringify(recs); const back: Rec[] = JSON.parse(js);
const mk = (k: number) => (r: Rec) => r.score % k === 0;
const counts = [2, 3, 5, 7].map((k) => back.filter(mk(k)).length);
recs.sort((a, b) => a.score - b.score || a.id - b.id);
console.log([agg.length, agg[0].g, agg[0].avg.toFixed(3), js.length, counts.join(","), recs[0].id, recs[N - 1].id].join(" "));
