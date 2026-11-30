// Independent exact oracle using the fast-doubling identities, with F(0)=0 and F(1)=1.
function fibonacciPair(index) {
  if (index === 0) return [0n, 1n];
  const [a, b] = fibonacciPair(Math.floor(index / 2));
  const even = a * (2n * b - a);
  const odd = a * a + b * b;
  return index % 2 === 0 ? [even, odd] : [odd, even + odd];
}

function check(condition, message) {
  if (!condition) throw new Error(message);
}

export default {
  async test(_controller, env) {
    let priorVisit;
    let firstInexact;
    let firstNull;
    const start = Number(env.START);
    const end = Number(env.END);
    for (let visit = start; visit <= end; visit++) {
      // This is an in-process workerd service binding. It has no network destination.
      const res = await env.APP.fetch("https://fixture.invalid/message");
      check(res.status === 200, "Unexpected response status " + res.status);
      const body = await res.json();
      const current = body.current.counter;
      const exact = fibonacciPair(visit + 2)[0];
      if (visit === 1) check(body.previous === null, "First visit already had a predecessor");
      if (priorVisit) {
        check(JSON.stringify(body.previous) === JSON.stringify(priorVisit), "Visit history disconnected at " + visit);
      }
      priorVisit = body.current;
      if (current === null) {
        firstNull ??= visit;
      } else if (BigInt(current) !== exact) {
        firstInexact ??= visit;
      }
      if ([1, 2, 76, 77, 1474, 1475, 1476].includes(visit)) {
        console.log(JSON.stringify({ visit, current, previous: body.previous?.counter ?? null,
          exact: visit <= 77 ? String(exact) : undefined }));
      }
      if (visit === 77) check(body.previous.counter === 8944394323791464, "Lost state across restart at 77");
      if (visit === 1476) check(body.previous.counter === null && current === null, "Overflow did not survive restart");
    }
    console.log(JSON.stringify({ start, end, firstInexact, firstNull }));
    if (start === 1) check(firstInexact === undefined && firstNull === undefined, "Precision control failed");
    if (start === 77) check(firstInexact === 77 && firstNull === 1475, "Expected witnesses were absent");
  }
};
