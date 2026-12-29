from clean import clean_file
from download import download
from load import load
from weather import load_weather

STEPS = [download, clean_file, load, load_weather]


def run():
    for number, step in enumerate(STEPS, start=1):
        print(f"\nStep {number} of {len(STEPS)}: {step.__name__}")
        step()
    print("\nPipeline finished")


if __name__ == "__main__":
    run()