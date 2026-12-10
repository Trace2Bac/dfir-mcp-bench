import {useEffect} from 'react';
import Head from '@docusaurus/Head';
import Link from '@docusaurus/Link';
import Layout from '@theme/Layout';
import Translate from '@docusaurus/Translate';
import {useHistory} from '@docusaurus/router';
import useBaseUrl from '@docusaurus/useBaseUrl';

export type MovedData = {from: string; targets: {to: string; label: string}[]};

// An old address: a case ID that was renamed, or a patch page from before the
// server was part of its path. With one target the page goes there at once;
// with several (a patch name more than one server uses) it lists them. It is
// kept out of the search index, so only the current address is found.
export default function MovedPage({data}: {data: MovedData}) {
  const history = useHistory();
  const one = data.targets.length === 1 ? data.targets[0].to : null;
  const href = useBaseUrl(one ?? '/');
  useEffect(() => {
    if (one) history.replace(href + window.location.search + window.location.hash);
  }, [one, href]);
  return (
    <Layout title={data.from}>
      <Head>
        <meta name="robots" content="noindex" />
        {one && <meta httpEquiv="refresh" content={`0; url=${href}`} />}
      </Head>
      <main className="container margin-vert--lg">
        <p>
          {one ? (
            <Translate id="moved.one" values={{from: <code>{data.from}</code>}}>
              {'{from} has moved to this address:'}
            </Translate>
          ) : (
            <Translate id="moved.several" values={{from: <code>{data.from}</code>}}>
              {'More than one page now has the name {from}. Choose one:'}
            </Translate>
          )}
        </p>
        <ul>
          {data.targets.map(t => (
            <li key={t.to}>
              <Link to={t.to}>{t.label}</Link>
            </li>
          ))}
        </ul>
      </main>
    </Layout>
  );
}
