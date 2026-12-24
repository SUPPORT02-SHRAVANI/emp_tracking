# Copyright (c) 2026, Softworld and contributors
# For license information, please see license.txt
#
# FTTH Payment: one payment received against an FTTH Work Order (child table "Payments Received" on its Billing
# tab). Created: 2026-12-23. User: "we should get history of this too like how much paid how much remaining".
# The work order adds the rows up into Amount Received / Amount Pending and sets the Payment Status from them
# (FTTHWorkOrder.set_payment_totals).

from frappe.model.document import Document


class FTTHPayment(Document):
	pass
