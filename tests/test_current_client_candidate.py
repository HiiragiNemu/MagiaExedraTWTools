import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads((ROOT/p).read_bytes())

def test_current_candidate_versions_keep_previous_releases():
    for k,v,code,older in [('JP','3.25.1',26120119,['3.24.5','3.22.0','3.21.2','3.21.1','3.21.0','3.18.0']),('TW','1.2.3',26112616,['1.2.1','1.1.4','1.1.3','1.1.2','1.0.5'])]:
        m=read('manifests/'+('jp-' if k=='JP' else '')+'known-releases.json')
        assert [x['versionName'] for x in m['releases']]==[v]+older
        assert m['latestVersion']==v and m['releases'][0]['versionCode']==code
        for r in m['releases'][:2]:
            d=read('docs/'+k+'_CLIENT_'+r['versionName']+'_VERIFICATION.json')
            assert d['signatureVerification']['status']=='PASS'
            pin='signingCertificateSha256' if k=='TW' else 'signerCertificateSha256'
            assert r[pin]==m['releases'][2][pin]==d['signerCertificateSha256']
            assert d['xapk']['sha256']==r['sha256'] and d['splits']==r['splits']
            sums=(ROOT/'mobile'/('SHA256SUMS-'+k.lower()+'-'+r['versionName']+'.txt')).read_text()
            assert all(x['sha256'] in sums for x in [r,*r['splits'].values()])
            if r['versionName']!=v:
                assert d['publicationStatus']==r['publicationStatus']=='LOCAL_ONLY'
                continue
            assert d['toolsVersion']=='1.4.4'
            assert d['publicationStatus']==r['publicationStatus']==m['publicationStatus']
            if m['publicationStatus']=='PUBLISHED':
                receipt=m['publicationVerification']
                assert receipt==d['publicationVerification'] and receipt['status']=='PASS' and not receipt['authenticated']
                asset=next(x for x in receipt['assets'] if x['name'].endswith('.xapk'))
                assert asset['url']==m['latestEndpoint'] and asset['bytes']==r['length']
                assert asset['githubDigest']=='sha256:'+r['sha256'] and asset['rangeMatchesLocal']
            else:
                assert m['publicationStatus']=='PENDING_PUBLICATION' and m['publicationVerification'] is None
            if k=='JP':
                assert d['runtime']['installation']==d['runtime']['loginAndGameplay']=='NOT_TESTED_FOR_THIS_VERSION'
            else:
                assert d['runtime']['launch']=='EXITED_TO_PLAY_ACQUISITION' and d['runtime']['loginAndGameplay']=='NOT_REACHED'
                t=(ROOT/'mobile/install_tw_termux.sh').read_text()
                assert f'EXPECTED_VERSION_NAME="{v}"' in t and f'EXPECTED_VERSION_CODE="{code}"' in t
                for key,x in zip(('XAPK','BASE','ASSETS','ARM64'),(r,*(r['splits'][a] for a in ('base','base_assets','config.arm64_v8a')))):
                    assert f'EXPECTED_{key}_SIZE="{x["length"]}"' in t and f'EXPECTED_{key}_SHA256="{x["sha256"]}"' in t

