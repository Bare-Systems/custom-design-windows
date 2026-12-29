function StudioAbout({ jsxRuntime, Link, contact, paragraphs, image }) {
    const { jsx, jsxs } = jsxRuntime;

    return jsxs("div", { className: "studio-page", children: [
        jsxs("section", { className: "studio-hero studio-about-hero", "aria-labelledby": "studio-about-title", children: [
            jsxs("div", { className: "studio-hero-copy", children: [
                jsx("p", { className: "studio-location", children: "Fort Lauderdale, Florida" }),
                jsx("h1", { id: "studio-about-title", children: "About Custom Design Windows" }),
                jsx("p", { className: "studio-hero-description", children: "Custom window fashions since 1984." }),
                jsx(ConsultationButton, { jsxRuntime, Link, to: contact }),
            ] }),
            jsxs("figure", { className: "studio-profile", children: [
                jsx("img", { src: image, alt: "", width: 189, height: 220, decoding: "async" }),
                jsxs("figcaption", { children: [
                    jsx("p", { className: "studio-profile-name", children: "Dale Ellen Iarossi" }),
                    jsx("p", { className: "studio-profile-credential", children: "Window Fashion Certified Professional (WFCP)" }),
                ] }),
            ] }),
        ] }),
        jsx(StudioPageSections, { jsxRuntime, paragraphs, headings: ["How the studio began", "How I work"] }),
    ] });
}

function StudioTreatments({ jsxRuntime, Link, contact, paragraphs, photo }) {
    const { jsx, jsxs } = jsxRuntime;
    const { src, alt, width, height, position } = photo;

    return jsxs("div", { className: "studio-page", children: [
        jsxs("section", { className: "studio-hero studio-treatments-hero", "aria-labelledby": "studio-treatments-title", children: [
            jsxs("div", { className: "studio-hero-copy", children: [
                jsx("h1", { id: "studio-treatments-title", children: "Custom window treatments" }),
                jsx("p", { className: "studio-hero-description",
                    children: "Made-to-measure draperies, shades, and blinds for homes and businesses." }),
                jsx(ConsultationButton, { jsxRuntime, Link, to: contact }),
            ] }),
            jsx("div", { className: "studio-treatment-image", children: jsx("img", {
                src, alt, width, height, style: { objectPosition: position },
                decoding: "async", fetchPriority: "high",
            }) }),
        ] }),
        jsx(StudioPageSections, { jsxRuntime, paragraphs,
            headings: ["Residential treatments", "Commercial treatments", "Fabrics and hardware", "Flame-retardant options"] }),
    ] });
}

function StudioPageSections({ jsxRuntime: { jsx, jsxs }, headings, paragraphs }) {
    return jsx("div", { className: "studio-sections", children: headings.map((heading, index) =>
        jsxs("section", { children: [
            jsx("h2", { children: heading }),
            jsx("p", { children: paragraphs[index] }),
        ] }, heading)
    ) });
}
