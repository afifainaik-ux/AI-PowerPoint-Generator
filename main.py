"""Command line: python main.py "Your topic" --slides 6 --theme light"""
import argparse
import re

from dotenv import load_dotenv

from builder import build
from themes import THEMES


def demo_deck():
    """A built-in deck describing this project, to test layouts without an API key."""
    from agent import Deck, Slide
    data = [
        ("How the agent works", "bullets",
         ["Plans search queries for the topic", "Searches the web and removes duplicate links",
          "Checks for missing information and searches again", "Writes slides, then reviews its own draft"],
         "An agent decides its next step from what it has found."),
        ("Project modules", "two_column",
         ["llm.py talks to the language model", "research.py collects web results",
          "agent.py controls the workflow", "builder.py draws the slides",
          "themes.py stores colours and fonts", "main.py and app.py take user input"],
         "Each file has one job."),
        ("Reliability measures", "cards",
         ["Schema validation of model replies", "Retries with increasing delay", "Wikipedia fallback search",
          "Limits on points per slide", "Source links on the last slides", "Web text treated as untrusted"],
         "Expect failures and plan for them."),
    ]
    slides = [Slide(title=a, layout=b, points=c, takeaway=d, notes="Demo slide.") for a, b, c, d in data]
    deck = Deck(title="AI-Based Auto PowerPoint Generator", subtitle="Offline demo deck",
                slides=slides, key_takeaways=["The model returns data, Python draws slides",
                                              "Research comes before writing", "Review catches mistakes"])
    return deck, []


def main():
    load_dotenv()
    p = argparse.ArgumentParser(description="AI PowerPoint generator")
    p.add_argument("topic", nargs="?")
    p.add_argument("--slides", type=int, default=6, choices=range(3, 13), metavar="3-12")
    p.add_argument("--theme", default="midnight", choices=THEMES)
    p.add_argument("--demo", action="store_true", help="build a sample deck, no API key needed")
    args = p.parse_args()
    if not args.demo and not args.topic:
        p.error("give a topic, or use --demo")

    if args.demo:
        deck, sources = demo_deck()
        name = "demo"
    else:
        from agent import run_agent
        deck, sources = run_agent(args.topic, args.slides)
        name = re.sub(r"\W+", "_", args.topic).strip("_")[:50] or "deck"
    print("Saved:", build(deck, sources, args.theme, f"{name}.pptx"))


if __name__ == "__main__":
    main()
