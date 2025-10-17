import database
import analyzer
import telegram_bot
import gmail_fetcher

def main():
    print("--- Job Alert Agent started ---")
    print("Initializing database...")
    database.init_db()

    print("Fetching new jobs from Gmail...")
    jobs_to_process = gmail_fetcher.fetch_emails()

    if not jobs_to_process:
        print("No new jobs to process. Agent finished.")
        return

    print(f"--- Found {len(jobs_to_process)} new jobs to process ---")

    for job in jobs_to_process:
        print(f"\n--- Processing job: {job['url'][-20:]} ---")

        if database.job_exists(job['url']):
            print("Job has already been processed. Skipping.")
            continue
        
        try:
            print("Job is new. Sending to the analyzer...")
            analysis_result = analyzer.analyze_job_posting(job["description"])

            if analysis_result and analysis_result.get("is_match"):
                print(f"MATCH FOUND! Score: {analysis_result.get('score')}")
                telegram_bot.send_notification(
                    job_url=job['url'],
                    analysis_result=analysis_result
                )
            else:
                print("Not a good match. Skipping notification.")

            print("Adding job to the database...")
            database.add_job(job['url'])
        
        except Exception as e:
            print(f"An error occurred while processing job {job['url'][-20:]}: {e}")
    
    print("\n--- Agent Finished ---")

if __name__ == "__main__":
    main()
