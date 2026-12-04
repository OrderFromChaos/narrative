## Verify the page

For a cleanup of a page that exists, follow the steps of **To clean up a page** in `nar:page`
(R14-cleanup-steps) up to the run of `verify.py`.

Run the `verify.py` of `nar:page` on the page, with the command under **Verify a page** in
`nar:page`. The folder of `nar:page` is the base directory on the first line of `nar:page` after the
skill loads. Follow **Prose review** of `nar:core` for each review list in the output of
`verify.py`. Then check the page against the checklist of `nar:page`, and against each rule of this
skill, one rule at a time.