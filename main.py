#!/usr/bin/env python3
"""
PDF Watermark Remover - Removes "Made with gamma" watermarks from PDF files.

This tool modifies PDF binary data to remove watermark images and associated URI links.
"""

import argparse
import sys
from pathlib import Path

IMAGE_SIG = b'/Image'
URI_SIG = b'/URI'


def remove_watermarks(input_file: Path, output_file: Path, search_distance: int = 300) -> int:
    """
    Remove watermarks from PDF by zeroing out image and URI data.

    Args:
        input_file: Path to input PDF file
        output_file: Path to output PDF file
        search_distance: Maximum distance to search for URI near Image signature

    Returns:
        Number of watermarks removed
    """
    try:
        with open(input_file, 'rb') as f:
            data = bytearray(f.read())

        start_pos = 0
        removals_count = 0

        while True:
            img_pos = data.find(IMAGE_SIG, start_pos)
            if img_pos == -1:
                break

            print(f"✅ Found '/Image' at position {img_pos}")

            # Search for URI signature near the image
            search_start = max(0, img_pos - search_distance)
            uri_pos = data.find(URI_SIG, search_start, img_pos + search_distance)

            if uri_pos != -1:
                print(f"✅ Found 'URI' near '/Image' at position {uri_pos}")

                # Zero out the Image signature and some surrounding data
                for i in range(max(0, img_pos - 2), min(len(data), img_pos + 5)):
                    data[i] = 0

                # Zero out the URI signature and some surrounding data
                for i in range(max(0, uri_pos - 1), min(len(data), uri_pos + 6)):
                    data[i] = 0

                removals_count += 1
            else:
                print(f"❌ No 'URI' found near '/Image' at position {img_pos}")

            start_pos = img_pos + 1

        with open(output_file, 'wb') as f:
            f.write(bytes(data))

        print(f"✅ Processed file saved as {output_file}")
        print(f"📊 Total watermarks potentially removed: {removals_count}")

        return removals_count

    except FileNotFoundError:
        print(f"❌ Error: File '{input_file}' not found")
        return -1
    except PermissionError:
        print(f"❌ Error: Permission denied accessing file")
        return -1
    except Exception as e:
        print(f"❌ Error: {e}")
        return -1


def main():
    parser = argparse.ArgumentParser(
        description="Remove 'Made with gamma' watermarks from PDF files",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py -i input.pdf -o output.pdf
  python main.py input.pdf output.pdf
        """
    )

    parser.add_argument(
        '-i', '--input',
        type=Path,
        help='Input PDF file path'
    )

    parser.add_argument(
        '-o', '--output',
        type=Path,
        help='Output PDF file path'
    )

    parser.add_argument(
        '-d', '--distance',
        type=int,
        default=300,
        help='Search distance for URI near Image (default: 300 bytes)'
    )

    args = parser.parse_args()

    # Handle both argument styles
    if args.input and args.output:
        input_file = args.input
        output_file = args.output
    elif len(sys.argv) == 3:  # Positional arguments
        input_file = Path(sys.argv[1])
        output_file = Path(sys.argv[2])
    elif len(sys.argv) == 1:  # Interactive mode
        input_file = Path(input("Введите название pdf файла: "))
        output_file = Path(input("Введите название нового pdf файла: "))
    else:
        parser.print_help()
        sys.exit(1)

    # Validate input file
    if not input_file.exists():
        print(f"❌ Error: Input file '{input_file}' does not exist")
        sys.exit(1)

    # Check if input is PDF
    if input_file.suffix.lower() != '.pdf':
        print(f"⚠️ Warning: Input file may not be a PDF (extension: {input_file.suffix})")

    print(f"📄 Processing: {input_file} -> {output_file}")
    print('-' * 50)

    result = remove_watermarks(input_file, output_file, args.distance)

    if result >= 0:
        print(f"✅ Successfully processed {input_file.name}")
    else:
        print(f"❌ Failed to process {input_file.name}")
        sys.exit(1)


if __name__ == "__main__":
    main()