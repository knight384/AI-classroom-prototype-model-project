# 07 Account And Preference Experience

Account checks verified claims, session token and matching active /v1/me before showing a signed email claim when present. Without email the page keeps the status and does not print a raw learner ID. Synthetic standalone tokens include the fixture email for this test. Integrated tokens retain the missing-claim path.

The account page keeps one Sign out form and a dashboard return link for active users. Its preference guidance distinguishes the browser theme cookie from session guide selection. Other workspace pages keep sign-out in the appearance disclosure. Escape restores summary focus. Leaving the disclosure or changing routes dismisses it. Redirects and generic auth errors are unchanged.
