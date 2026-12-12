import { defineConfig } from "vitepress";
import llmstxtPlugin from "vitepress-plugin-llmstxt";

// https://vitepress.dev/reference/site-config
export default defineConfig({
  title: "Python is Like C#",
  description:
    "A guide for backend devs. If you already know Python, learning C# is easier than you think! This guide maps modern typed Python (uv, Pydantic, ty, FastAPI, SQLAlchemy) to C# 15 and .NET 11.",
  sitemap: {
    hostname: "https://python-is-like-csharp.chrlschn.dev",
  },
  vite: {
    plugins: [
      llmstxtPlugin({
        hostname: "https://python-is-like-csharp.chrlschn.dev",
      }),
    ],
  },
  head: [
    ["link", { rel: "icon", type: "image/svg+xml", href: "/favicon.svg" }],
    ["link", { rel: "icon", type: "image/png", sizes: "32x32", href: "/favicon-32.png" }],
    [
      "meta",
      {
        property: "og:image",
        content:
          "https://python-is-like-csharp.chrlschn.dev/python-csharp.png",
      },
    ],
    [
      "meta",
      {
        property: "twitter:image",
        content:
          "https://python-is-like-csharp.chrlschn.dev/python-csharp.png",
      },
    ],
  ],
  themeConfig: {
    logo: "/csharp-logo.png",

    nav: [
      { text: "Home", link: "/" },
      { text: "Intro", link: "/pages/intro-and-motivation" },
      {
        text: "TypeScript Edition",
        link: "https://typescript-is-like-csharp.chrlschn.dev/",
      },
      { text: "About", link: "https://www.linkedin.com/in/charlescchen/" },
    ],

    editLink: {
      pattern:
        "https://github.com/CharlieDigital/python-is-like-csharp/blob/main/docs/:path",
    },

    sidebar: [
      {
        text: "Guide",
        items: [
          { text: "Intro and Motivation", link: "/pages/intro-and-motivation" },
          {
            text: "C# for the AI Age",
            link: "/pages/csharp-for-the-ai-age",
          },
          { text: "Getting Started", link: "/pages/getting-started" },
          {
            text: "Basics",
            collapsed: true,
            items: [
              { text: "Variables", link: "/pages/basics/variables" },
              { text: "Types", link: "/pages/basics/types" },
              { text: "Nulls", link: "/pages/basics/nulls" },
              { text: "Strings", link: "/pages/basics/strings" },
              { text: "Enums", link: "/pages/basics/enums" },
              { text: "Collections", link: "/pages/basics/collections" },
              { text: "Error Handling", link: "/pages/basics/error-handling" },
              { text: "Conditionals", link: "/pages/basics/conditionals" },
              { text: "Iteration", link: "/pages/basics/iteration" },
              { text: "Comments", link: "/pages/basics/comments" },
              { text: "Functions", link: "/pages/basics/functions" },
              { text: "Classes and Types", link: "/pages/basics/classes" },
              {
                text: "Unions and Closed Hierarchies",
                link: "/pages/basics/unions-and-closed-hierarchies",
              },
              {
                text: "Unpacking and Spread",
                link: "/pages/basics/destructuring-spread",
              },
              { text: "Generics", link: "/pages/basics/generics" },
              { text: "Async/Await", link: "/pages/basics/async-await" },
              { text: "Packages vs Projects", link: "/pages/basics/projects" },
              {
                text: "import vs using",
                link: "/pages/basics/import-vs-using",
              },
              { text: "CLI and Tooling", link: "/pages/basics/cli-tooling" },
            ],
          },
          {
            text: "Intermediate",
            collapsed: true,
            items: [
              { text: "LINQ", link: "/pages/intermediate/linq" },
              { text: "Tuples", link: "/pages/intermediate/tuples" },
              {
                text: "Extension Methods",
                link: "/pages/intermediate/extension-methods",
              },
              {
                text: "Iterators and Enumerables",
                link: "/pages/intermediate/iterators-enumerables",
              },
              {
                text: "Unit Testing",
                link: "/pages/intermediate/unit-testing",
              },
              {
                text: "FastAPI vs Minimal API",
                link: "/pages/intermediate/fastapi-vs-minimal-api",
              },
              {
                text: "Litestar vs Controller API",
                link: "/pages/intermediate/litestar-vs-controller-api",
              },
              {
                text: "Decorators vs Attributes",
                link: "/pages/intermediate/decorators-vs-attributes",
              },
              {
                text: "Databases and ORMs",
                link: "/pages/intermediate/databases-and-orms",
              },
            ],
          },
          {
            text: "Advanced",
            collapsed: true,
            items: [
              {
                text: "Generators and Yield",
                link: "/pages/advanced/generators-yield",
              },
              {
                text: "JSON Serialization",
                link: "/pages/advanced/json-serialization",
              },
              { text: "Reflection", link: "/pages/advanced/reflection" },
              { text: "Channels", link: "/pages/advanced/channels" },
              {
                text: "🚧 Source Generation (Roslyn)",
                link: "/pages/advanced/source-generation-roslyn",
              },
            ],
          },
          {
            text: "Ergonomics",
            collapsed: true,
            items: [
              {
                text: "Switch Expression",
                link: "/pages/bonus/switch-expression",
              },
              { text: "Partial Classes", link: "/pages/bonus/partial-classes" },
              { text: "🚧 Global Using", link: "/pages/bonus/global-usings" },
            ],
          },
          {
            text: "How Do I...",
            collapsed: true,
            items: [
              {
                text: "Set up Formatters & Type Checkers?",
                link: "/pages/how-to/code-formatting",
              },
              {
                text: "Interface with the Backend?",
                link: "/pages/how-to/openapi-bindings",
              },
              {
                text: "🚧 Build for Other Platforms?",
                link: "/pages/how-to/cross-platform-build",
              },
              {
                text: "🚧 Find Useful Packages?",
                link: "/pages/how-to/find-useful-packages",
              },
            ],
          },
        ],
      },
    ],

    socialLinks: [
      {
        icon: "github",
        link: "https://github.com/CharlieDigital/python-is-like-csharp",
      },
    ],
  },
});
