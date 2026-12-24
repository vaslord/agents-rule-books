# Glossary guide

Use the project's existing glossary, context map and formatting. Where no convention exists, start a single `GLOSSARY.md` when the first definition is agreed. Create a map only when separate glossaries need navigation.

Choose a preferred term within each context. Define it in one or two sentences using business language. Mention a confusing synonym only when it prevents a real mistake. Keep examples, implementation details and architectural choices out of the glossary.

## Example

**Cancellation** ends the obligation to fulfill the cancelled part of an order.

**Refund** returns funds to the payer for a previously captured payment.

The ordering team owns cancellations. The payments team owns refunds. A cancellation can trigger a refund request. A completed refund requires confirmation from payments.

## Check the distinction

If an unpaid order is cancelled, fulfillment stops and no money moves. If only one paid item is cancelled, the other items remain active. Confirm how the refundable amount is determined before specifying a payment expectation.
