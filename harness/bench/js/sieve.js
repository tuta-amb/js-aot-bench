function sieve(n) {
    const a = new Uint8Array(n + 1);
    let c = 0;
    for(let i = 2; i <= n; i++){
        if (a[i] === 0) {
            c++;
            for(let j = i * 2; j <= n; j += i)a[j] = 1;
        }
    }
    return c;
}
let s = 0;
for(let r = 0; r < 5; r++)s += sieve(10000000);
const arr = [];
for(let i = 0; i < 2000000; i++)arr.push(i * 2);
let sum = 0;
for(let i = 0; i < arr.length; i++)sum += arr[i] % 7;
console.log(s + " " + sum);
