# NCAICR website

> **New website:** the version with the admin panel, farming tools and application forms is in [`web/`](web/README.md). The pages described below are the older, fixed website.

Nepal Center for Agricultural Innovation and Climate Resilience

This folder contains a ready-to-serve static website. Its 25 pages have separate URLs, a shared navigation layout and a common footer. All page content, images, fonts, video and PDFs are local. JavaScript handles interactive controls such as the mobile menu, gallery, map and email drafts.

## Publish to GitHub Pages

1. Extract the ZIP on your computer. Open the folder containing `index.html`.
2. In your website repository, upload **all the extracted files and folders together** to the publishing directory. For a branch deployment from the root, `index.html` should be at the top level next to `team.html`, `app.js`, `style.css`, `assets/` and `guides/`. Preserve lowercase names and folder structure. Uploading the ZIP alone will not publish the site.
3. Commit to `main`. In **Settings → Pages**, select **Deploy from a branch**, then **main** and **/ (root)**. If deploying from an existing `docs/` folder, put the contents there and select **/docs** instead.
4. After GitHub finishes deploying, use **Visit site**. A project site usually has a URL like `https://USERNAME.github.io/REPOSITORY/`. Test the Team and Contact links and download a worksheet.

There is no build or dependency installation step for hosting. To preview the site locally, open `index.html` or run `python -m http.server 8000` in this directory and visit `http://localhost:8000/`.

## Content and contact details

- The supplied NCAICR logo is stored as `assets/logo.png`. The header and footer use the smaller `assets/emblem.webp`. The browser icon is `assets/favicon.png`.
- Eight team photographs are stored in `assets/team/`. For Aayush Neupane, Shristi Paudel and Melina Khannal, initials appear until their photographs are available. Sushila Parajuli's spelling follows the existing website.
- The contact email is `ncaicr.org@gmail.com`. The form prepares a draft in the visitor's email app. The visitor reviews and sends it. The copy option is available for visitors using webmail. This static site has no server-side inbox, submission database or anonymous reporting system.
- Three worksheets in `guides/` include updated email footers and fillable fields. Use a compatible PDF viewer to save responses.
- The agricultural illustrations and silent video are from the previous site. They illustrate themes and do not document completed NCAICR activities. Project concepts and the proposed research design retain their original status.

## Maintain the site

You can edit the generated HTML directly. For repeatable edits across all pages, use the optional source files instead. The generator will replace direct edits to the HTML pages when it runs.

1. Edit `source/content.mjs` to update the roster, programs, projects and other records. Use trusted text and public links only. Do not put personal documents, private keys or credentials in the publishing folder.
2. In a team row, the third value is a relative file path, for example `'assets/team/portrait.webp'`. Keep it empty to use initials. The first nine rows are committee members. The last two are executive staff.
3. The shared header, footer, page copy and layout templates live in `source/build.mjs`. Styles are in `style.css` and interactions are in `app.js`.
4. Run `node source/build.mjs` from this folder with Node.js 18 or newer. No external packages are needed. Preview your changes and commit the regenerated HTML files together with the updated source and assets.

For optional data, use records of these shapes in the corresponding arrays. Replace the sample values with approved content before publishing. The first published projects and partners replace the project concepts and partnership opportunities. Use ISO dates and Nepal local times. Only include locations approved for publication.

```js
projects: [{title:'Title', status:'Ongoing', image:'solar', text:'Details', lat:26.66, lng:87.27}],
events: [{title:'Title', date:'2027-01-08', time:'10 AM NPT', location:'Venue', presenter:'Presenter', organizer:'Organizer', description:'Details'}],
partners: [{name:'Name', scope:'National', logo:'assets/partner.svg', url:'https://example.org'}],
updates: [{title:'Title', date:'2027-01-08', excerpt:'Summary', text:'Article', image:'soil', press:false}],
awards: [{title:'Title', description:'Details'}],
videos: [{title:'Title', url:'https://example.org'}]
```

Valid project statuses are `Ongoing` and `Completed`. Partner scopes are `National` and `International`. For a press release use `press:true`. Current statistics come from the number of themes, people and worksheets. Set `statistics` to three `[number, 'label']` pairs to use alternative published figures.

## Credits

Manrope and Newsreader are distributed under the SIL Open Font License. The licenses are in `assets/fonts/`. The indicative outline of Nepal comes from Natural Earth, 1:10m Admin 0 Countries, public domain. The optional social icons come from Simple Icons v11 and belong to the respective brands.

