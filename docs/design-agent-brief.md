## **Agent Brief, Full Working Version: Add new posts to a web**

*PMI | Foundations of Agentic AI | Module 4*

### **1. The Problem**

**Candidate**

Add a post to a website based on a book

**Note**

Create new posts on a website on a recurring basis—daily, weekly, or monthly, as defined—to add content and increase visibility, based on a document or book.

**Why it matters**

Without a steady flow of posts the website goes quiet, and the book's content reaches fewer readers. Writing each post by hand takes time that the supervisor would rather spend on other work.

**Trigger**

Thursday at 19:00 -\> new web post and Instagram and X messages

**Who is involved**

- The agent: reads the book and the post list, drafts the post and messages, publishes after approval
- The supervisor: approves or rejects each set of messages, and corrects drafts
- Readers and subscribers: receive the post on the website and social channels

**Where the work begins and ends**

Begins with the Thursday 19:00 trigger. Ends when the post and both messages are published, or saved as WordPress drafts if they are not approved.

**Steps in the workflow**

1. Read the last post published, the ordered list of posts, find the next post, and read the book section for it.

2. Generate the next post for the website.

3. Check the post against the quality criteria in §3. Mark it as low quality in the approval message if it fails.

4. Generate the X message and the Instagram message to publish the post.

5. Send the post and the two messages to the human supervisor via Telegram.

6. Block until the supervisor answers; the agent does not continue until it receives yes or no. If no answer arrives by 21:00 on the same Thursday, the agent saves the three items as WordPress drafts and sends the supervisor a reminder.

7. If the answer is yes, publish the post to WordPress. If that succeeds, publish the X message, then the Instagram message, and add the post to the ordered list. If any step fails, alert the supervisor and save the failed item as a draft.

8. If the answer is no, save the three items as WordPress drafts.

**Frictions**

- The supervisor may not answer in time, so the agent stays blocked and nothing is published that Thursday.
- The image sources and their rights are not defined.
- Only one supervisor approves posts, so there is no backup approver.
- Quality is checked only by word count and images, not by factual accuracy.

**Frequency**

weekly

**Winning criterion**

One post published every Thursday, with supervisor approval, and no missed weeks.

### **2. Why It's Agent-Ready**

**Recurring?**

Yes. The same steps run every Thursday, producing one post and two messages each time.

**Inputs identifiable?**

Yes. The agent receives a book in PDF format, the ordered list of posts, and the last post published. The ordered list decides which post is next; the book supplies the content. This holds only if the book is divided into sections that map to posts, which needs to be confirmed.

**Output definable?**

Yes. The output is one web post, one X message, and one Instagram message. The supervisor can recognise a good output with the checks in §3: more than 300 words, 2 images, 2 external links that resolve, and the X and Instagram limits.

**Stakes manageable?**

Yes. Nothing is published without the supervisor's approval, and rejected or failed items are saved as drafts for correction. The worst realistic outcome is a late post, or a post that the supervisor has to fix.

**Why an agent, not simple automation?**

Publishing is fixed and could be automated. Drafting is not: turning a book section into a post that engages readers and fits the three channels needs judgement about content and tone, which a fixed template cannot provide.

**Viable?**

Yes, with conditions. WordPress, Telegram, X and Instagram access are confirmed. The gaps listed in §7 must be closed before building.

### **3. Agent Role**

**Observe**

Thursday 19:00. The agent starts its run then; publication happens after the supervisor approves, the same evening.

**Decide**

Inputs: the book PDF, the ordered list of posts, and the last post published.

The agent decides on its own:
1. The next post: the first section after the last post published
2. The wording of the post and the two messages

The agent does not decide whether anything is published. That decision belongs to the supervisor.

**Act**

Draft a web post based on the book to engage the website's readers, in the language of the book:
1. Build the next post
2. Build the X message
3. Build the Instagram message
4. Send the post and both messages through Telegram to the supervisor for approval
5. If the supervisor says yes, publish and update the list (see step 7 of §1)

**Evaluate**

Flags when the post text is under 300 words, has fewer than 2 images, has an external link that does not resolve, or when the book section does not contain enough material to write one.

**Boundaries: the agent will not**

- Publish anything without a yes from the supervisor
- Add facts that are not in the book
- Change the book or the ordered list, except to add the post it published
- Reply to comments or messages on any channel
- Post to X or Instagram if the WordPress post failed

**End-to-end summary**

Each Thursday at 19:00 the agent reads the list of posts, selects the next one, drafts the web post from the book, builds the X and Instagram messages, and sends them to the supervisor for approval. If the supervisor says yes, the agent publishes the post and messages; if no, or if there is no answer by 21:00, the agent saves them as WordPress drafts.

**Success metric (acceptance criteria)**

- The web post has more than 300 words, 2 linked images, and 2 external web links that resolve.
- The X message fits within 280 characters and links to the web post.
- The Instagram message has 1 image and links to the web post.

### **4. Tools and access**

**Tools / systems required**

WordPress, Telegram, X, Instagram access

**Data inputs needed**

- A PDF of the book, text-readable (not scanned)
- The ordered list of posts, with the location and format to be confirmed
- The last post published, read from the ordered list

**Access clearly available**

WordPress (yes), Telegram (yes), X (yes), Instagram (yes)

**Constraints to verify**

- X: the API access level must allow posting
- Instagram: publishing requires a business account and an image the platform can fetch
- WordPress: the account must be allowed to create posts and drafts

### **5. Risks and What Could Go Wrong**

**Failure scenarios**

- Cannot access the book PDF, or a section has no usable text
- Cannot access WordPress
- Cannot reach Telegram: the messages are not sent, nothing is published, and the agent retries on the next run
- WordPress post is live but the X or Instagram message fails: the supervisor is alerted and the failed message is saved as a draft
- An API token has expired: the run stops and the supervisor is alerted
- The same post is published twice on a retry: the agent checks the ordered list before publishing

**Potential impact of errors**

- A wrong or misleading statement from the book is published under the website's name
- A partial publish leaves the post live on one channel but not on the others
- A duplicate post appears on the website

**Blast radius**

- The WordPress site and its subscribers do not find the new post on the expected day

**Detection signals**

- The new post is not released by the expected time
- No supervisor answer by 21:00
- A post is live on WordPress but a social message is missing

**Containment plan**

The supervisor corrects the drafts in WordPress and publishes them manually.

### **6. Human in the Loop**

**Oversight mode**

in-the-loop

**What requires approval**

Every post and both messages, before anything is published.

**Review vs. approval**

The human approves every post before anything is published. If the agent flags a low-quality draft, the supervisor answers no, which saves the drafts for correction in WordPress before they are published.

**Triggers for intervention**

- Low quality draft: less than 300 words, fewer than 2 images, or a link that does not resolve
- Not enough material in the book for the post
- A failed publish step
- No answer by 21:00

**Where the agent must not act independently**

- Publishing without a yes
- Correcting factual claims without the supervisor
- Posting to social channels when the WordPress post has failed

**How supervisor oversight shifts**

More time reviewing and approving drafts before each Thursday publish

### **7. Ready to Build?**

**Barriers (technical / policy / dependencies)**

- WordPress connection
- Telegram connection
- X connection and posting permission
- Instagram business account connection and image hosting
- Location and format of the ordered list of posts
- Image sources and rights

**Data readiness**

Yes. The book is available; the ordered list's location is the same of the book; the image sources are in the web.

**Access readiness**

Partly. The accounts exist; X and Instagram posting permissions need checking.

**Stakeholder readiness**

Yes. The supervisor approves each Thursday by 21:00.

**Ownership readiness**

The supervisor is the approver, and also the owner who maintains the agent and the Telegram bot.

**Skills and capacity readiness**

To confirm. Someone needs to maintain the agent and fix failed publishes.
