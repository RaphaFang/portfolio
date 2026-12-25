// The pages were written for plotly 2, where a title could be plain text
for (const name of ["newPlot", "react"]) {
    const draw = Plotly[name];
    Plotly[name] = (el, data, layout = {}, ...rest) => {
        for (const part of [layout, ...Object.keys(layout).filter(k => /^[xy]axis/.test(k)).map(k => layout[k])])
            if (typeof part.title == "string") part.title = { text: part.title };
        for (const t of data) if (typeof t.colorbar?.title == "string") t.colorbar.title = { text: t.colorbar.title };
        return draw(el, data, layout, ...rest);
    };
}
