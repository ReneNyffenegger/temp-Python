#!/usr/bin/env python3
# vim: foldmethod=marker foldmarker={{{,}}}

import asyncio

from playwright.async_api import TimeoutError as PlaywrightTimeoutError
from playwright.async_api import async_playwright

async def main(): # {{{
   async with async_playwright() as playwright:
    # Set headless=True to run the browser invisibly.
      browser = await playwright.chromium.launch(headless=False)
      page = await browser.new_page()

    # Capture the video URL even when the video element uses a blob URL.
      videoUrls = []
      videoRequested = asyncio.Event()

      def captureVideo(request): # {{{
         if request.url.startswith('https://video.twimg.com/') and '.mp4' in request.url.split('?')[0]:
            videoUrls.append(request.url)
            videoRequested.set()
      # }}}

      page.on('request', captureVideo)

      postUrl = 'https://x.com/Dawn0u/status/2135362813854187853'
      await page.goto(postUrl, wait_until='domcontentloaded')

    # Wait for the post's video rather than selecting an unrelated image.
      postId = postUrl.rstrip('/').split('/')[-1]
      post = page.locator('article').filter(has=page.locator(f'a[href*="/status/{postId}"]')).first
      try:
         await post.locator('video').first.wait_for(timeout=30000)
      except PlaywrightTimeoutError:
         raise RuntimeError('Post video did not appear; X may require a login or the post may be unavailable.') from None

    # X commonly serves GIF animations as MP4 rather than GIF files.
      try:
         await asyncio.wait_for(videoRequested.wait(), timeout=15)
      except TimeoutError:
         raise RuntimeError('No MP4 video request was found for the post.') from None

      videoUrl = videoUrls[0]
      print('Video URL:', videoUrl)

    # Download the complete video rather than a browser media range.
      response = await page.request.get(videoUrl)
      if not response.ok:
         raise RuntimeError(f'Video download failed: HTTP {response.status}')
      with open('downloaded.mp4', 'wb') as videoFile:
         videoFile.write(await response.body())

      await browser.close()
# }}}

asyncio.run(main())
