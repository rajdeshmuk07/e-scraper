#!/usr/bin/env python3
"""
eCourts Cause List Scraper - Command Line Interface
Provides CLI access to the scraper functionality
"""

import argparse
from datetime import datetime, timedelta
from scraper import ECourtsScraper
from database import Database
import sys
import json

def main():
    """
    Main CLI entry point
    """
    parser = argparse.ArgumentParser(
        description='eCourts Cause List Scraper - Download district court cause lists',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  %(prog)s --district delhi --today
  %(prog)s --district mumbai --date 2025-10-15
  %(prog)s --district bangalore --tomorrow --causelist
  
For more information, visit: https://districts.ecourts.gov.in
        '''
    )
    
    # Required arguments
    parser.add_argument(
        '--district',
        type=str,
        required=True,
        help='District name (e.g., delhi, mumbai, bangalore)'
    )
    
    # Date arguments (mutually exclusive)
    date_group = parser.add_mutually_exclusive_group()
    date_group.add_argument(
        '--today',
        action='store_true',
        help='Use today\'s date (default)'
    )
    date_group.add_argument(
        '--tomorrow',
        action='store_true',
        help='Use tomorrow\'s date'
    )
    date_group.add_argument(
        '--date',
        type=str,
        help='Specific date in YYYY-MM-DD format'
    )
    
    # Optional arguments
    parser.add_argument(
        '--causelist',
        action='store_true',
        help='Fetch cause list (default action)'
    )
    
    parser.add_argument(
        '--no-db',
        action='store_true',
        help='Skip saving to database'
    )
    
    parser.add_argument(
        '--output',
        type=str,
        default='results.json',
        help='Output JSON file (default: results.json)'
    )
    
    parser.add_argument(
        '--verbose',
        '-v',
        action='store_true',
        help='Verbose output'
    )
    
    args = parser.parse_args()
    
    # Determine date
    if args.tomorrow:
        date = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
    elif args.date:
        try:
            # Validate date format
            datetime.strptime(args.date, '%Y-%m-%d')
            date = args.date
        except ValueError:
            print("❌ Error: Invalid date format. Use YYYY-MM-DD")
            sys.exit(1)
    else:  # args.today or default
        date = datetime.now().strftime('%Y-%m-%d')
    
    # Display header
    print("\n" + "=" * 70)
    print("⚖️  eCourts Cause List Scraper - CLI Mode")
    print("=" * 70)
    print(f"📍 District: {args.district.upper()}")
    print(f"📅 Date: {date}")
    print(f"💾 Database: {'Disabled' if args.no_db else 'Enabled'}")
    print("=" * 70 + "\n")
    
    # Initialize scraper
    try:
        scraper = ECourtsScraper(args.district, date)
        
        # Perform scraping
        results = scraper.scrape()
        
        # Save to database if not disabled
        if not args.no_db and results['status'] == 'success':
            db = Database()
            for pdf in results['pdfs']:
                db.insert_record(
                    district=args.district.lower(),
                    date=date,
                    file_path=pdf['file_path'],
                    url=pdf['url'],
                    file_size=pdf.get('file_size', 0)
                )
            print(f"💾 Records saved to database")
        
        # Display summary
        print("\n" + "=" * 70)
        print("📊 SUMMARY")
        print("=" * 70)
        print(f"Status: {results['status'].upper()}")
        print(f"PDFs Downloaded: {len(results['pdfs'])}")
        print(f"Errors: {len(results['errors'])}")
        
        if results['pdfs']:
            print("\n📄 Downloaded Files:")
            for pdf in results['pdfs']:
                size_mb = pdf.get('file_size', 0) / (1024 * 1024)
                print(f"  • {pdf['file_path']} ({size_mb:.2f} MB)")
        
        if results['errors'] and args.verbose:
            print("\n❌ Errors:")
            for error in results['errors']:
                print(f"  • {error}")
        
        print("=" * 70 + "\n")
        
        # Exit with appropriate code
        sys.exit(0 if results['status'] == 'success' else 1)
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Operation cancelled by user")
        sys.exit(130)
    except Exception as e:
        print(f"\n❌ Fatal Error: {str(e)}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()