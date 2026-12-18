# Supported Intents and Commands

| Intent | Example triggers | Behaviour |
|---|---|---|
| greeting | hi; hello; hey there | Fixed informational reply |
| goodbye | bye; goodbye; see you later | Fixed informational reply |
| thanks | thanks; thank you; thanks a lot | Fixed informational reply |
| order_status | where is my order; track my order; order status | Asks for order ID if missing, then gives status |
| cancel_order | cancel my order; i want to cancel an order; please cancel my purchase | Asks for order ID if missing, then confirms cancellation |
| return_policy | what is your return policy; can i return an item; how many days to return | Explains policy, then asks if user wants return steps (yes/no follow-up) |
| refund | when will i get my refund; refund status; where is my money | Fixed informational reply |
| shipping_info | how long does shipping take; shipping charges; do you offer free delivery | Fixed informational reply |
| payment_methods | what payment methods do you accept; can i pay with upi; do you accept credit cards | Fixed informational reply |
| discounts | do you have any offers; discount codes; any coupons available | Fixed informational reply |
| account_help | i forgot my password; how do i reset my password; i cannot log in | Fixed informational reply |
| product_availability | is this item in stock; when will it be back in stock; is the product available | Fixed informational reply |
| contact_support | how can i contact you; customer care number; support email | Fixed informational reply |
| human_agent | talk to a human; connect me to an agent; i want to speak to a person | Fixed informational reply |
| bot_identity | who are you; what can you do; are you a robot | Fixed informational reply |

Fallback: any message below 0.30 confidence gets a fallback reply; 0.30-0.45 gets 'Did you mean...?'.

## Commands
- Web: `New chat` button clears the session; `/history` URL shows the session log as JSON
- Console: `/history` shows the conversation, `quit` or `exit` ends it