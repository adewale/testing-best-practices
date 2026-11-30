
test("forwards the declared multipart JPEG type and original bytes", async () => {
  const original = readFileSync("test/test-small.jpg");
  const uploadedName = process.env.LEMPICKA_UPLOAD_NAME || "photo.jpg";
  const form = new FormData();
  form.append("image", new Blob([original], { type: "image/jpeg" }), uploadedName);
  replicate = () => prediction({ status: "succeeded", output: "https://images.invalid/portrait.jpg" });

  const response = await mf.dispatchFetch("http://localhost/transform", {
    method: "POST",
    ...(await multipart(form)),
  });
  assert.equal(response.status, 200);
  assert.equal(calls.length, 1);
  const images = calls[0].body.input.image_input;
  assert.equal(images.length, 1);
  const parts = /^data:([^;]+);base64,(.*)$/.exec(images[0]);
  assert.ok(parts, "expected a base64 image data URI");
  const decoded = Buffer.from(parts[2], "base64");
  const sameBytes = original.equals(decoded);
  console.log("Multipart observation", JSON.stringify({
    uploadedName, mediaType: parts[1], byteLength: decoded.length, sameBytes,
  }));
  assert.ok(sameBytes, "outbound image bytes must match the uploaded file");
  assert.equal(parts[1], "image/jpeg");
});
