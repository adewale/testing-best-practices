function same(label, actual, expected) {
  if (actual !== expected) {
    throw Error(label + ": expected " + JSON.stringify(expected) + ", got " + JSON.stringify(actual));
  }
}

function integerDigits(token) {
  const [mantissa, exponent = "0"] = token.toLowerCase().split("e");
  const [whole, fraction = ""] = mantissa.split(".");
  const integer = BigInt(whole + fraction);
  const places = Number(exponent) - fraction.length;
  if (places >= 0) return String(integer * 10n ** BigInt(places));
  const divisor = 10n ** BigInt(-places);
  return integer % divisor === 0n ? String(integer / divisor) : token;
}

export default {
  async test(controller, env) {
    const { start, terms } = env.ROWS;
    let last;
    for (const [offset, expected] of terms.entries()) {
      const visit = start + offset;
      const city = "Visit " + visit;
      const response = await env.APP.fetch("https://fixture.invalid/message", { cf: { city } });
      same("HTTP", response.status, 200);
      same("media type", response.headers.get("Content-Type"), "application/json");
      const raw = await response.text();
      // Preserve exact JSON number tokens. A JS numeric expectation would round F79 too.
      const wire = JSON.parse(raw, (key, value, token) =>
        key === "counter" && typeof value === "number" ? integerDigits(token.source) : value
      );
      const page = JSON.parse(raw);
      same("visit " + visit + " exact JSON digits", wire.current.counter, expected);
      same("visit " + visit + " displayed digits", String(page.current.counter), expected);
      same("current city", wire.current.location.city, city);
      if (visit === 1) {
        same("first previous", wire.previous, null);
      } else {
        if (wire.previous == null) throw Error("visit " + visit + ": previous visit " + (visit - 1) + " is missing");
        same("previous city", wire.previous.location.city, "Visit " + (visit - 1));
        same("previous counter", wire.previous.counter, offset ? terms[offset - 1] : env.ROWS.prior);
        if (last) same("previous timestamp", wire.previous.timestamp, last.timestamp);
      }
      if (visit <= 3 || visit >= 76) {
        console.log("visit=" + visit + " counter=" + wire.current.counter +
          " JSON type=" + typeof page.current.counter +
          " previous=" + (wire.previous?.counter ?? "null"));
      }
      last = wire.current;
    }
  },
};
