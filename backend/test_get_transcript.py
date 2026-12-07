from get_transcript import get_transcript

lecture_id = 2

result = get_transcript(lecture_id)

if result:
    print("Transcript retrieved successfully!")
    print("Language:", result["language"])

    print("\nTRANSCRIPT")

    for segment in result["segments"]:
        print(
            f'[{segment["start"]}s - {segment["end"]}s] '
            f'{segment["text"]}'
        )
else:
    print("No transcript found!")