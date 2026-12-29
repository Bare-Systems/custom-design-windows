function ClientReviews({ jsxRuntime: { jsx, jsxs }, photo, reviews }) {
    const excerpts = [
        "Dale worked tirelessly to bring me different ideas, fabrics and installation options.",
        "Dale took her time with us to help with the style and fabric selection.",
        "Dale measured, designed and installed the window treatments throughout my home and provided exceptional client service.",
        "She definitely raises the bar in the 'custom design window' industry.",
        "She came, measured, brought samples, and within less than a month, the shades that I had put off getting for several years were installed making a huge difference in our home.",
        "Her installer was efficient and very exact. The length of the drape was precise and the final product is gorgeous.",
        "We wanted something classy, but with a beach theme. Custom Design Windows found exactly what we were looking for.",
        "She made sure that the curtains were exactly how we wanted them. She brought many samples and helped tremendously with the decision process.",
        "She has done full-length drapes for my front room and they are beautiful.",
        "Not only was the product on time and budget, the installation was done professionally.",
    ];

    function renderReview({ text, author, type }, index) {
        const paragraphs = text.split("\n\n");
        const excerpt = excerpts[index] && text.includes(excerpts[index]) ? excerpts[index] : paragraphs[0];
        const authorId = "review-author-" + index;

        return jsxs("article", { className: "client-review", "aria-labelledby": authorId, children: [
            jsx("blockquote", { className: "client-review-quote",
                children: jsx("p", { children: "“" + excerpt + "”" }) }),
            jsxs("div", { className: "client-review-byline", children: [
                jsx("p", { id: authorId, children: author }),
                type && jsx("p", { className: "client-review-type", children: type }),
            ] }),
            jsxs("details", { className: "client-review-details", children: [
                jsxs("summary", { "aria-describedby": authorId, children: [
                    jsx("span", { className: "client-review-expand", children: "Read full review" }),
                    jsx("span", { className: "client-review-collapse", children: "Close full review" }),
                    jsx("span", { className: "client-review-toggle", "aria-hidden": true }),
                ] }),
                jsx("blockquote", { className: "client-review-full", children:
                    paragraphs.map((paragraph, number) => jsx("p", { children: paragraph }, number)) }),
            ] }),
        ] }, author);
    }

    const { src, alt, width, height, position } = photo;

    return jsxs("div", { className: "client-reviews", children: [
        jsxs("section", { className: "client-reviews-intro", "aria-labelledby": "client-reviews-title", children: [
            jsxs("div", { className: "client-reviews-intro-copy", children: [
                jsx("h1", { id: "client-reviews-title", children: "Client reviews" }),
                renderReview(reviews[0], 0),
            ] }),
            jsx("div", { className: "client-reviews-image", children: jsx("img", {
                src, alt, width, height, style: { objectPosition: position },
                decoding: "async", fetchPriority: "high",
            }) }),
        ] }),
        jsxs("section", { className: "client-reviews-list", "aria-labelledby": "more-client-reviews", children: [
            jsx("h2", { id: "more-client-reviews", children: "More from our clients" }),
            jsx("div", { className: "client-reviews-grid", children:
                reviews.slice(1).map((review, index) => renderReview(review, index + 1)) }),
        ] }),
    ] });
}
