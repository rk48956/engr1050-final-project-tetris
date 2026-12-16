# ENGR 1050 final project site

A three-page project website published with GitHub Pages.

| Page | File | What goes on it |
|---|---|---|
| Overview | `index.html` | Team name, goal, what you achieved, a photo |
| Components | `components.html` | Each part, how you tested it, photos or video |
| Final demo | `demo.html` | What the demo should do, and video of it |

Other folders: `media/` holds photos and videos, `code/` holds the
CircuitPython files that run on the Pico. `style.css` sets the look.
`TODO.md` is the checklist of what is left.

## Put the site online (about 10 minutes)

You need a free GitHub account and a laptop. One person does this.

1. **Unzip** the site zip. You should see `index.html` at the top level of
   the unzipped folder.
2. **Create a repository.** On github.com click **+** (top right) →
   **New repository**. Owner: your username. Name: short, no spaces, for
   example `engr1050-final-project`. Choose **Public**. Leave everything
   else unticked. Click **Create repository**.
3. **Upload the files.** On the new repository page click **uploading an
   existing file**. Open the unzipped folder, select everything *inside* it
   (the three `.html` files, `style.css`, `README.md`, `TODO.md`, and the
   `code` and `media` folders) and drag it all into the browser. Wait for
   the list to finish, then click **Commit changes**.
4. **Check the layout.** `index.html` must be on the repository's front
   page, not inside another folder. If you see a single folder instead,
   you dragged the folder itself: delete it and repeat step 3.
5. **Turn on GitHub Pages.** **Settings** → **Pages**. Under *Build and
   deployment* set **Source** to *Deploy from a branch*, **Branch** to
   `main` and `/ (root)`, then **Save**.
6. **Get your address.** Wait one or two minutes and refresh the Pages
   settings. A box says *Your site is live at*
   `https://USERNAME.github.io/REPOSITORY/`. That address is what you
   submit.
7. **Add teammates.** **Settings** → **Collaborators** → **Add people**.

If the address shows a 404, wait another minute, then check that the
repository is Public and that step 4 is right.

## Edit a page

1. Open the `.html` file on GitHub and click the **pencil** icon.
2. Yellow boxes are text you still need to write. Replace the sentence,
   then delete `class="todo"` from the tag around it so the yellow goes away.

   Before: `<p class="todo">WRITE: what you set out to make.</p>`
   After: `<p>Our goal was to ...</p>`
3. Click **Commit changes**. The live site updates in about a minute.
   If it looks unchanged, hard-refresh (Ctrl+Shift+R, or Cmd+Shift+R on a Mac).

## Add a photo or video

1. Open the `media` folder on GitHub → **Add file** → **Upload files** →
   drag the file in → **Commit changes**. Use simple names with no spaces,
   like `final-demo.mp4`.
2. In the page, add or fix the tag:
   - Photo: `<img src="media/NAME.jpg" alt="what the photo shows" width="560">`
   - Video: `<video src="media/NAME.mp4" controls width="560"></video>`
3. The browser upload takes files up to 25 MB, about a minute of phone
   video. For a longer one, upload it to YouTube as **Unlisted**, click
   **Share** → **Embed**, and paste that code into the page in place of
   the `<video>` tag.

File names are case-sensitive on the live site: `Demo.MP4` and `demo.mp4`
are different files.

## Update the code

Open the `code` folder → **Add file** → **Upload files** → drag in the new
version with the same name → **Commit changes**. It replaces the old one.

## Before you submit

Work through `TODO.md`. Submit the `github.io` address, not the repository
address.
