# Weekly teaching updates

1. Export the slides as a PDF named `COURSE-YEAR-sNN.pdf`, for example `uvic-2027-s03.pdf`. Save it in `teaching/assets/slides/`. Check the file for participant information before posting.
2. In the matching session in `teaching/courses/`, replace `<span>Slides: after the session</span>` with `<a href="../assets/slides/uvic-2027-s03.pdf">Slides (PDF)</a>`. Adjust the filename for the course and week.
3. Copy `teaching/guides/gita-2-47.html` for a new guide. Update the title, passage, source, context, key terms and questions. Use separated Devanāgarī, then separated IAST, then the credited translation. Add a card in `teaching/index.html`, a link in the session and a new URL in `sitemap.xml`. Put any guide PDF in `teaching/assets/guides/` before linking it.
4. Keep “Recording: not available” unless the program permits posting and everyone present consents. Only share the instructor's presentation, with no participant faces, voices, names or questions. Replace the recording span with `<a href="https://www.youtube.com/watch?v=ID">Recording</a>` using the approved ID. Keep Zoom links and registration in the institution’s system.
5. Run `python3 scripts/build_content.py` to refresh the integrated session lists, then `python3 scripts/build_search_index.py` and `python3 scripts/audit_site.py`. Review at 375 px in both themes and with JavaScript disabled. Commit and push to `redesign/si-ux` for review. Wait for Lok’s approval before merging to the GitHub Pages publishing branch.

## One-time setup

When the publication is ready, replace the signup notice in the hub’s newsletter section with the Substack iframe at `https://HANDLE.substack.com/embed` and a plain publication link. Site footers already point to this section. Use the approved Oxford recording ID in a titled iframe at `https://www.youtube-nocookie.com/embed/ID` on the talk page.

## Independent seminars

Keep the seminar waitlist separate from course communication. Once the address and form are approved, update the waitlist section in `seminars/index.html` with a link to a form collecting only name and email. Confirm dates, Pacific time, CAD fees, reduced rates and the recommended edition before opening registration. Add the approved payment link to the detail page only at launch. Send Zoom access privately after payment.

For a new offering, copy `seminars/gita-chapter-two.html` and revise the title, dates, sessions, materials and registration. Keep the independence disclaimer. Add the page to the sitemap and the Upcoming grid. Move completed offerings into a Past seminars list at the bottom of the hub and remove active registration links.
