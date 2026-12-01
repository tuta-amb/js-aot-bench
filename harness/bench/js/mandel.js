const W = 1600, H = 1200, MAXI = 100;
let total = 0;
for(let py = 0; py < H; py++){
    for(let px = 0; px < W; px++){
        const x0 = px / W * 3.5 - 2.5, y0 = py / H * 2 - 1;
        let x = 0, y = 0, i = 0;
        while(x * x + y * y <= 4 && i < MAXI){
            const t = x * x - y * y + x0;
            y = 2 * x * y + y0;
            x = t;
            i++;
        }
        total += i;
    }
}
console.log(total);
