import { expect, it } from "vitest";
import { TextHighlighter } from "../src/index.js";

it("marks the longer phrase with the shorter keyword first", () => {
  const text = "Google Cloud Platform helps teams build on Google Cloud.";
  const actual = new TextHighlighter().highlight(text, ["Google Cloud", "Google Cloud Platform"]);
  expect(actual).toBe("<mark>Google Cloud Platform</mark> helps teams build on <mark>Google Cloud</mark>.");
});

it("marks the standalone word and leaves precomposed and decomposed plurals intact", () => {
  const text = "cafe, cafés, cafe\u0301s.";
  const words = Array.from(new Intl.Segmenter("fr", { granularity: "word" }).segment(text))
    .filter((segment) => segment.isWordLike)
    .map((segment) => segment.segment);
  expect(words).toEqual(["cafe", "cafés", "cafe\u0301s"]);
  expect(new TextHighlighter().highlight(text, ["cafe"])).toBe("<mark>cafe</mark>, cafés, cafe\u0301s.");
});

it("preserves the spelling of a fully matched decomposed word", () => {
  const text = "Menu: cafe\u0301s.";
  expect(new TextHighlighter().highlight(text, ["cafe\u0301s"])).toBe("Menu: <mark>cafe\u0301s</mark>.");
});
