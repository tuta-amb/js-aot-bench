async function step(i) {
    return i & 3;
}
async function main() {
    let s = 0;
    for(let i = 0; i < 300000; i++)s += await step(i);
    const ps = [];
    for(let i = 0; i < 1000; i++)ps.push(step(i));
    const r = await Promise.all(ps);
    console.log(s + " " + r.reduce((a, b)=>a + b, 0));
}
main();
