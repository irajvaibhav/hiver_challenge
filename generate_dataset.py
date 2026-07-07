import json

# Synthetic past customer emails and the replies that were sent (grounding database)
history = [
    {
        "id": "hist_1",
        "category": "billing",
        "subject": "Question about pricing plans",
        "query": "Hi, I am looking at Hiver for our team of 8. Can you explain the pricing? Is there a discount for annual billing?",
        "reply": "Hi! Thanks for reaching out. Our Lite plan is $15/user/month, and the Pro plan is $39/user/month (billed annually). If you choose annual billing, you save about 20% compared to monthly billing. Let me know if you would like to set up a demo!"
    },
    {
        "id": "hist_2",
        "category": "billing",
        "subject": "Requesting a refund",
        "query": "Hello, we subscribed to Hiver last week but realized it doesn't fit our current workflow. Can we get a refund for our first month?",
        "reply": "Hi there. I'm sorry to hear Hiver wasn't the right fit. We offer a full 14-day money-back guarantee for all new subscriptions. Since you signed up last week, I have processed a full refund for your payment. It should appear in your account in 5-10 business days."
    },
    {
        "id": "hist_3",
        "category": "sync_issue",
        "subject": "Shared inbox not syncing",
        "query": "Hey support, one of my team members cannot see emails in our support@ shared inbox. Other members see them fine. Please help.",
        "reply": "Hi. This usually happens if the user hasn't been assigned to the shared inbox in Hiver settings, or if their Hiver Gmail extension needs a refresh. Please check your Hiver Admin Dashboard under Shared Inboxes to verify they are added, and ask them to reload Gmail."
    },
    {
        "id": "hist_4",
        "category": "sync_issue",
        "subject": "Gmail extension not loading",
        "query": "The Hiver panel is not showing up inside my Gmail. I've tried refreshing multiple times. I am on Chrome.",
        "reply": "Hello. Sorry for the trouble. Please try the following: 1) Make sure the Hiver extension is enabled in chrome://extensions. 2) Clear your browser cache and cookies. 3) Restart Chrome. If it still doesn't load, try reinstalling the extension."
    },
    {
        "id": "hist_5",
        "category": "user_management",
        "subject": "Adding a new team member",
        "query": "Hi support, how do I invite a new support agent to our Hiver account? I am an admin.",
        "reply": "Hi! To add a new team member, go to the Hiver Admin Console, click on 'Users', and then click 'Add User'. Enter their email address, and they will receive an invite to download the extension and join the shared inbox."
    },
    {
        "id": "hist_6",
        "category": "user_management",
        "subject": "Role permissions",
        "query": "Can we restrict some users from closing tickets or exporting reports in our shared inbox?",
        "reply": "Hello. Yes, you can. Hiver supports roles like Admin, Supervisor, and Agent. To change permissions, go to Users in the Admin Console, select the user, and change their role. You can customize role permissions in the Settings panel."
    },
    {
        "id": "hist_7",
        "category": "feature_request",
        "subject": "Auto-responders for off hours",
        "query": "Does Hiver have a way to automatically reply to customers who email us outside our business hours?",
        "reply": "Hi! Yes, Hiver has an auto-responder feature. You can set this up under Shared Inbox Settings -> Auto-responders. You can configure custom templates and specify your working hours so replies only send when you are away."
    },
    {
        "id": "hist_8",
        "category": "feature_request",
        "subject": "Exporting analytics to CSV",
        "query": "Is it possible to download our response time reports? We need them in Excel format.",
        "reply": "Hi. Yes, you can export any analytics report. Go to the Analytics tab in Hiver, select the report you want (e.g., Team Performance), set your date range, and click the 'Export' button in the top right to download a CSV file."
    },
    {
        "id": "hist_9",
        "category": "collision",
        "subject": "Two agents replying to same email",
        "query": "Hi, we had an issue today where two agents started drafting replies to the same customer email. Doesn't Hiver prevent this?",
        "reply": "Hi there. Hiver has a 'Collision Detection' feature. When one agent is viewing or writing a reply, others will see a warning indicator at the bottom of the email. Please make sure collision alerts are enabled in your Shared Inbox settings."
    },
    {
        "id": "hist_10",
        "category": "gmail_integration",
        "subject": "Shared labels in Gmail",
        "query": "If I apply a Gmail label to an email in the shared inbox, does it sync to other team members' Gmail?",
        "reply": "Hello! Hiver doesn't sync native Gmail labels. Instead, you should use 'Hiver Tags'. When you add a Hiver Tag to an email, it syncs instantly across all team members' Gmail panels so everyone sees the same tag status."
    }
]

# Synthetic incoming emails to test our response generator and evaluator
test_cases = [
    {
        "id": "test_1",
        "category": "billing",
        "subject": "Pricing for a team of 15",
        "query": "Hello, we are evaluating Hiver for 15 support agents. What are your pricing plans? Do you have annual billing discounts?",
        "reference_reply": "Hi there! Our plans are Lite ($15/user/month) and Pro ($39/user/month) billed annually. Opting for annual billing gets you a 20% discount compared to monthly. Let me know if you'd like a custom demo for your team of 15!",
        "eval_criteria": [
            "mention Lite plan is $15/user/month",
            "mention Pro plan is $39/user/month",
            "state annual billing discount of 20%"
        ]
    },
    {
        "id": "test_2",
        "category": "billing",
        "subject": "Cancel and refund request",
        "query": "Hi, I signed up for a paid Hiver account 3 days ago. It turns out we don't need it. Can I cancel and get my money back?",
        "reference_reply": "Hi. I'm sorry Hiver didn't work out. Since you subscribed 3 days ago, you are fully covered by our 14-day refund guarantee. I have cancelled your account and processed a full refund, which should show up in 5-10 business days.",
        "eval_criteria": [
            "acknowledge cancellation or refund request",
            "mention the 14-day money-back guarantee/refund policy",
            "state refund processing time is 5-10 business days"
        ]
    },
    {
        "id": "test_3",
        "category": "sync_issue",
        "subject": "New employee cannot see the support inbox",
        "query": "Hello support, we just added a new support person. She logged in, but the support@ shared inbox is not showing up in her Gmail. What do we do?",
        "reference_reply": "Hi there. Please verify that this user has been added to the support@ shared inbox in the Hiver Admin Console. If she is added, please ask her to refresh her Gmail tab or reinstall the Hiver extension.",
        "eval_criteria": [
            "suggest verifying user is added to the shared inbox in Hiver Admin Console",
            "suggest refreshing/reloading Gmail",
            "suggest reinstalling or checking the Hiver extension"
        ]
    },
    {
        "id": "test_4",
        "category": "feature_request",
        "subject": "Can we send automated replies at night?",
        "query": "Hi team, we get a lot of emails at night. Can Hiver auto-respond to them telling customers we will reply in the morning?",
        "reference_reply": "Hi. Yes, Hiver supports auto-responders. You can configure these in Shared Inbox Settings -> Auto-responders. You can write your custom message and define your working hours so it only triggers during off-hours.",
        "eval_criteria": [
            "confirm Hiver supports auto-responders",
            "direct the user to Shared Inbox Settings -> Auto-responders",
            "explain configuring business hours/off-hours templates"
        ]
    },
    {
        "id": "test_5",
        "category": "collision",
        "subject": "Prevent duplicate replies",
        "query": "Hi! We are having issues with agents replying to the same email at the same time. Does Hiver show if someone else is already typing a reply?",
        "reference_reply": "Hello. Yes, Hiver has a Collision Detection feature. When an agent opens or drafts a reply, a warning notification appears in other agents' Gmail panels. Check your settings to make sure Collision Alerts are turned on.",
        "eval_criteria": [
            "mention Collision Detection / Collision Alerts",
            "explain that a warning shows when another agent is writing a reply",
            "suggest checking or enabling this in settings"
        ]
    }
]

def main():
    with open("history_dataset.json", "w") as f:
        json.dump(history, f, indent=4)
    print("Generated history_dataset.json with 10 records.")

    with open("test_dataset.json", "w") as f:
        json.dump(test_cases, f, indent=4)
    print("Generated test_dataset.json with 5 records.")

if __name__ == "__main__":
    main()
