
from src.collectors.language_collector import LanguageCollector


collector = LanguageCollector()

data = collector.collect_languages(
    "python",
    "cpython"
)

if data:

    print("\n--- REPOSITORY LANGUAGE STATISTICS ---")

    for item in data:

        print(
            f"{item['language']}: "
            f"{item['bytes']:,} bytes "
            f"({item['percentage']}%)"
        )

else:

    print("No language data found.")
