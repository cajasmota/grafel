export const ex = () => fetch(`${process.env.FALLBACK_API}/x`);
export const sa = () => fetch(`${process.env.SAMPLE_API}/s`);
export const te = () => fetch(`${process.env.TEMPLATE_API}/t`);
export const real = () => fetch(`${process.env.REAL_SETTING}/real`);
