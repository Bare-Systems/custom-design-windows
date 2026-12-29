function TreatmentFaq({ jsxRuntime: { jsx, jsxs } }) {
    const entries = [
        {
            question: "Why select custom window treatments over ready-made treatments?",
            answers: [
                'Most of us have purchased "off the rack" or packaged window treatments in the past, which we refer to as "ready-made" treatments. They were economical at the time, but they never quite fit or looked right. Purchasing ready-made treatments typically leads to re-purchasing every three to five years, which is not cost effective. When I create custom treatments, I pay attention to details such as careful pattern matching and placement. You have a much greater selection of fabric choices and colors, so you get a fabric that perfectly complements your decor, and a treatment that exactly fits your window. Additionally, custom treatments are unique and you won\'t find in your neighbor\'s home.',
                "Custom drapes and shadings are usually made with better fabrics and linings than ready-mades. Different linings will provide you with different levels of either blackout or insulating qualities. Quality insulating linings will help you save on your air-conditioning or heating bills, whether you live in the Southeast or the Northeast. Custom window treatments can essentially end up saving you money. This is an investment that will greatly enhance your home's décor and value.",
            ],
        },
        {
            question: "Do I need to spend a small fortune on fabric to have beautiful window treatments?",
            answers: [
                "My company offers an extensive selection of gorgeous fabrics, but you don't need to spend a fortune to have stunning window treatments. By using professional techniques and a good quality lining, even a moderately priced fabric can look fabulous.",
            ],
        },
        {
            question: "Why choose Custom Design Windows?",
            answers: [
                "I create personal relationships with my clients so that I can fully understand their individual style, desires, and needs. I incorporate your personal style and ideas with my knowledge of the proper materials for each setting. I use only highly trained professional seamstresses, professional worktables, quality fabrics, hardware and professional installers.",
            ],
        },
    ];

    return jsxs("section", { className: "treatment-faq", "aria-labelledby": "treatment-faq-title", children: [
        jsx("div", { className: "treatment-faq-heading", children:
            jsx("h1", { id: "treatment-faq-title", children: "Frequently asked questions" }),
        }),
        jsx("div", { className: "treatment-faq-questions", children: entries.map(({ question, answers }) =>
            jsxs("details", { className: "treatment-faq-question", children: [
                jsxs("summary", { children: [
                    jsx("span", { children: question }),
                    jsx("span", { className: "coastal-disclosure-icon", "aria-hidden": true }),
                ] }),
                jsx("div", { className: "treatment-faq-answer", children:
                    answers.map(answer => jsx("p", { children: answer }, answer)),
                }),
            ] }, question)
        ) }),
    ] });
}
