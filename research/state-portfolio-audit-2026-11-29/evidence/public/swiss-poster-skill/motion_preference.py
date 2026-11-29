"""Exercise the demo's own route, CSS and scroll observer in a local Chromium tab."""

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from playwright.sync_api import sync_playwright


def render_route(repo, hono):
    # The checked-in .tsx contains standard JavaScript. Copy the bytes unchanged
    # so Node can load them as ESM and resolve the already-installed Hono module.
    with tempfile.TemporaryDirectory(prefix="swiss-demo-route-") as temp:
        stage = Path(temp)
        (stage / "node_modules").mkdir()
        (stage / "node_modules/hono").symlink_to(hono, target_is_directory=True)
        shutil.copyfile(repo / "website/src/index.tsx", stage / "index.mjs")
        renderer = """
            import app from './index.mjs';
            const response = await app.request('https://poster.test/');
            if (response.status !== 200) throw new Error(String(response.status));
            process.stdout.write(await response.text());
        """
        return subprocess.run(
            ["node", "--input-type=module", "--eval", renderer], cwd=stage,
            text=True, capture_output=True, check=True,
        ).stdout


def sample(heading):
    return heading.evaluate("""async element => {
        element.scrollIntoView({block: 'center', behavior: 'instant'});
        await new Promise(requestAnimationFrame);
        await new Promise(requestAnimationFrame);
        await Promise.allSettled(element.getAnimations().map(animation => animation.finished));
        const box = element.getBoundingClientRect();
        return {
            reduced: matchMedia('(prefers-reduced-motion: reduce)').matches,
            in_viewport: box.top >= 0 && box.bottom <= innerHeight,
            marked_visible: element.classList.contains('visible'),
            opacity: getComputedStyle(element).opacity
        };
    }""")


def main(repo, hono):
    document = render_route(repo, hono)
    with sync_playwright() as runner:
        browser = runner.chromium.launch(executable_path=shutil.which("chromium"))
        page = browser.new_page(viewport={"width": 680, "height": 480})

        def local_only(route):
            if route.request.url == "https://poster.test/":
                route.fulfill(status=200, content_type="text/html", body=document)
            else:
                route.abort()

        page.route("**/*", local_only)
        page.emulate_media(reduced_motion="reduce")
        page.goto("https://poster.test/")
        heading = page.locator("#manifesto h2.reveal")
        results = {"initially_reduced": sample(heading)}
        page.emulate_media(reduced_motion="no-preference")
        results["changed_to_no_preference"] = sample(heading)
        page.evaluate("window.scrollTo({top:0, behavior:'instant'})")
        page.wait_for_function("document.querySelector('#manifesto h2.reveal').getBoundingClientRect().top >= innerHeight")
        results["scrolled_back_into_view"] = sample(heading)
        page.reload()
        heading.evaluate("el => el.scrollIntoView({block:'center',behavior:'instant'})")
        page.wait_for_function("document.querySelector('#manifesto h2.reveal').classList.contains('visible')")
        results["reloaded_without_reduced_motion"] = sample(heading)
        browser.close()
    print(json.dumps(results, indent=2))
    assert all(x["in_viewport"] for x in results.values())
    assert [x["opacity"] for x in results.values()] == ["1", "0", "0", "1"]
    assert [x["marked_visible"] for x in results.values()] == [False, False, False, True]


if __name__ == "__main__":
    repo = Path(sys.argv[1]).resolve()
    hono = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else repo / "website/node_modules/hono"
    main(repo, hono)
