import { expect, it } from "vitest";
import { KeywordExtractor } from "../src/index.js";

it("fills two output slots after suppressing a near duplicate in the first two candidates", () => {
  const rank = ["orchid", "orchids", "cedar"];
  const extractor = new KeywordExtractor({
    n: 1,
    top: 2,
    dedupFunc: "levs",
    dedupLim: 0.8,
    keywordScorer(candidates) {
      return rank.map((keyword) => {
        const candidate = candidates.find((item) => item.normalizedKeyword === keyword);
        if (!candidate) throw new Error("Fixture did not produce " + keyword);
        return candidate;
      });
    },
  });
  expect(extractor.extractKeywords("orchid orchids cedar").map(([word]) => word)).toEqual(["orchid", "cedar"]);
});
