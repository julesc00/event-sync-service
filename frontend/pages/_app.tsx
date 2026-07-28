import type { AppProps } from "next/app";
import Head from "next/head";

export default function App({ Component, pageProps }: AppProps) {
  return (
    <>
      <Head>
        <title>Event Sync Service</title>
        <meta
          name="description"
          content="Unified view of client meetings from CRM and Calendar systems"
        />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <style>{`
          * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
          }
          
          body {
            background: #f5f5f5;
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Oxygen,
              Ubuntu, Cantarell, sans-serif;
            color: #333;
          }
          
          a {
            color: #1976d2;
            text-decoration: none;
          }
          
          a:hover {
            text-decoration: underline;
          }
        `}</style>
      </Head>
      <Component {...pageProps} />
    </>
  );
}
