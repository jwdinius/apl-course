import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';
import remarkMath from 'remark-math';
import rehypeKatex from 'rehype-katex';

export default defineConfig({
  markdown: {
    remarkPlugins: [remarkMath],
    rehypePlugins: [rehypeKatex],
  },
  integrations: [
    starlight({
      title: 'Automated Planning & Acting',
      description: 'Self-guided year-long course built on Ghallab/Nau/Traverso APL + AIMA',
      customCss: [
        './src/styles/custom.css',
        'katex/dist/katex.min.css',
      ],
      components: {
        // Inject the progress checkbox script and styles into every page
        Head: './src/components/Head.astro',
      },
      sidebar: [
        { label: 'Course Overview', link: '/' },
        { label: 'Glossary', link: '/glossary/' },
        { label: 'Reference Library', link: '/references/' },
        {
          label: 'Quarter 1 — Foundations & Classical Planning',
          items: [
            { label: 'Q1 Overview', link: '/q1/' },
            { label: 'Module 0 — Course Foundations', link: '/q1/module-0/' },
            { label: 'Module 1 — Deterministic Planning', link: '/q1/module-1/' },
          ],
        },
        {
          label: 'Quarter 2 — Hierarchical & Probabilistic',
          items: [
            { label: 'Q2 Overview', link: '/q2/' },
            { label: 'Module 2 — Hierarchical Task Networks', link: '/q2/module-2/' },
            { label: 'Module 3 — Probabilistic Models & RL', link: '/q2/module-3/' },
            { label: 'Module 4A — Behavior Trees: Foundations', link: '/q2/module-4a/' },
          ],
        },
        {
          label: 'Quarter 3 — Nondeterminism, Refinement, Temporal',
          items: [
            { label: 'Q3 Overview', link: '/q3/' },
            { label: 'Module 4B — BTs: Synthesis & Planning', link: '/q3/module-4b/' },
            { label: 'Module 5 — Nondeterministic Models', link: '/q3/module-5/' },
            { label: 'Module 6 — Hierarchical Refinement', link: '/q3/module-6/' },
            { label: 'Module 7 — Temporal Models', link: '/q3/module-7/' },
          ],
        },
        {
          label: 'Quarter 4 — Robotics & Emerging Topics',
          items: [
            { label: 'Q4 Overview', link: '/q4/' },
            { label: 'Module 8 — Motion, Manipulation & Robotics', link: '/q4/module-8/' },
            { label: 'Module 9 — LLMs, Perception & Goal Reasoning', link: '/q4/module-9/' },
            { label: 'Year Capstone', link: '/q4/capstone/' },
          ],
        },
      ],
    }),
  ],
});
