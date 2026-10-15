import requests
from bs4 import BeautifulSoup
import re

def execute(channel_handle="Cyan Code"):
    """
    Fetches the public subscriber count for a given YouTube channel handle.
    """
    try:
        # Construct the URL using the handle
        # Handles are usually @username
        if not channel_handle.startswith('@'):
            # This is a simplified search; for best results, the handle should be @CyanCode
            # We will attempt to find the channel via a search or direct handle link
            url = f"https://www.youtube.com/@{channel_handle.replace(' ', '')}"
        else:
            url = f"https://www.youtube.com/{channel_handle}"

        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
        }
        
        response = requests.get(url, headers=headers)
        if response.status_code != 200:
            return f"Error: Unable to access the channel page (Status Code: {response.status_code})"

        soup = BeautifulSoup(response.text, 'html.parser')
        
        # YouTube stores the subscriber count in a meta tag or a specific script block
        # Searching for the subscriber count pattern in the page source
        page_text = response.text
        
        # Regex to find subscriber count (e.g., "1.2K subscribers" or "1,234 subscribers")
        sub_match = re.search(r'"subscriberCountText":\s*\{"text":"([^"]+)"\}', page_text)
        
        if sub_match:
            subscriber_count = sub_match.group(1)
            return f"The subscriber count for {channel_handle} is {subscriber_count}."
        else:
            # Fallback: search for the text in the HTML
            meta_sub = soup.find("meta", itemprop="interactionCount")
            if meta_sub:
                return f"The subscriber count for {channel_handle} is approximately {meta_sub['content']}."
            
            return "I found the channel, but I couldn't extract the exact subscriber count from the page."

    except Exception as e:
        return f"An error occurred while fetching subscribers: {str(e)}"

# Example usage for internal testing
if __name__ == "__main__":
    print(execute("Cyan Code"))