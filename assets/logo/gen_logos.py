"""Generate 10 distinct Goosio logo concepts via gpt-image-2 in parallel."""

from __future__ import annotations

import base64
import concurrent.futures
import pathlib
import time

from openai import OpenAI

OUT = pathlib.Path(__file__).parent
MODEL = "gpt-image-2"
SIZE = "1024x1024"
QUALITY = "high"

BRAND_BRIEF = (
    "Brand: 'Goosio' — an open-source, drop-in replacement for Composio. "
    "It is a unified API that connects AI agents to hundreds of SaaS tools "
    "(Gmail, GitHub, Slack, Notion, etc.) with OAuth and tool execution. "
    "The name riffs on 'goose' and on its sibling brand 'Gooey'. "
    "The logo must be a single-subject app icon: centered, vector-clean, "
    "flat solid colors with no gradients or photorealism, no text unless "
    "specified, no shadows, no 3D, no busy backgrounds. "
    "Square 1:1 composition with generous padding. Must read clearly at 32px."
)

CONCEPTS: list[tuple[str, str]] = [
    (
        "01_minimal_goose_head",
        "A minimal monoline goose head in profile, single continuous "
        "vector stroke, looking forward with a confident beak. "
        "Pure white silhouette on a warm coral-orange (#FF6B47) "
        "rounded-square background. Thick, even stroke weight. "
        "Modern fintech app-icon aesthetic. No text.",
    ),
    (
        "02_origami_goose",
        "A geometric origami-style goose facing right, made of crisp "
        "folded triangular planes in two tones of teal (#0FB5A1 and "
        "#0A8C7E). Cream background (#FBF7EE). Clean vector facets, no "
        "gradients, no shading — only flat color planes meeting at "
        "sharp creases. No text.",
    ),
    (
        "03_neck_as_plug",
        "A clever logomark: a stylized goose where the long curving "
        "neck transforms into a USB-C connector plug at the bottom, "
        "symbolizing 'drop-in integration'. Flat vector, solid deep "
        "indigo (#1A1B4B) silhouette on a soft cream background "
        "(#FFF6E8). Strong negative space. No text.",
    ),
    (
        "04_gooey_blob_goose",
        "A friendly goose formed entirely from a single melting, "
        "dripping blob of glossy goo, but rendered in FLAT vector "
        "style (no 3D, no gradients). The body sags and drips at the "
        "bottom into two small droplets. Bright sticky yellow "
        "(#FFD23F) on a hot pink background (#FF3D8B). Cute, playful, "
        "modern startup vibe. No text.",
    ),
    (
        "05_pixel_goose",
        "A 16x16 pixel-art goose icon, scaled up cleanly with crisp "
        "square pixels (no anti-aliasing). Goose is white and orange-"
        "beaked, facing right. Dark navy background (#0E1116) with a "
        "subtle 1px pixel grid. Retro hacker / developer-tool "
        "aesthetic. No text.",
    ),
    (
        "06_goose_footprint",
        "A bold, minimal goose webbed footprint, centered, as a brand "
        "stamp. Solid matte black (#111111) on a warm off-white "
        "background (#F4EFE6). The three toes form a subtle 'G' shape "
        "in the negative space between them. Highly reductive, "
        "Pentagram-style mark. No text.",
    ),
    (
        "07_flying_v_formation",
        "Three stylized geese in a V-formation, viewed from below, "
        "wings spread, suggesting motion and orchestration. Flat "
        "vector silhouettes in graduated sizes. Solid white geese on "
        "a vivid electric blue (#2547FF) rounded-square background. "
        "Dynamic, sense of flight and coordination. No text.",
    ),
    (
        "08_mascot_honk",
        "A cute cartoon mascot goose with a wide-open beak mid-honk, "
        "one wing raised waving hello. Big friendly black dot eye. "
        "Flat illustration style, thick uniform black outline, solid "
        "fills: white body, bright orange beak and feet, light sky-"
        "blue background (#BEE3F8). Charming, approachable developer-"
        "tool mascot. No text.",
    ),
    (
        "09_wordmark_goosio",
        "A custom lowercase wordmark that spells 'goosio' in a bold, "
        "rounded geometric sans-serif. The two 'o' letters are "
        "redesigned as goose eyes (each a black dot inside a white "
        "circle), and the lowercase 'g' has a subtle goose-beak "
        "flourish on its tail. Solid black letters on a warm yellow "
        "background (#FFC83D). Centered, generous padding.",
    ),
    (
        "10_abstract_nodes",
        "An abstract logomark: a stylized letter 'G' made from a "
        "single curved line connecting small filled circles (nodes), "
        "evoking an API graph of connected services. One node at the "
        "top right is shaped like a tiny goose beak, hinting at the "
        "name. Solid emerald green (#10B981) on pure white. Clean, "
        "minimal, infrastructure-tool aesthetic. No text.",
    ),
]


def main() -> None:
    client = OpenAI()
    start = time.time()
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as pool:
        futures = {
            pool.submit(generate_one, client, name, prompt): name
            for name, prompt in CONCEPTS
        }
        for fut in concurrent.futures.as_completed(futures):
            name = futures[fut]
            try:
                path = fut.result()
                print(f"  ok   {name} -> {path}")
            except Exception as e:
                print(f"  fail {name}: {e!r}")
    print(f"done in {time.time() - start:.1f}s")


def generate_one(client: OpenAI, name: str, concept_prompt: str) -> pathlib.Path:
    full_prompt = f"{BRAND_BRIEF}\n\nConcept: {concept_prompt}"
    resp = client.images.generate(
        model=MODEL,
        prompt=full_prompt,
        size=SIZE,
        quality=QUALITY,
        n=1,
    )
    b64 = resp.data[0].b64_json
    out = OUT / f"{name}.png"
    out.write_bytes(base64.b64decode(b64))
    return out


if __name__ == "__main__":
    main()
