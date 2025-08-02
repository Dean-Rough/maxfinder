import { Html, Head, Main, NextScript } from 'next/document'

export default function Document() {
  return (
    <Html lang="en">
      <Head>
        <meta name="description" content="MaxFinder - Your personal Air Max 1 deal finder" />
        <link rel="icon" href="/logo/SVG/MF-Logo-Black.svg" />
        <link rel="stylesheet" href="https://use.typekit.net/iqm1bnv.css" />
      </Head>
      <body>
        <Main />
        <NextScript />
      </body>
    </Html>
  )
}