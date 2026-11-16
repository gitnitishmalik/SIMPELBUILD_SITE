"""Publish the access gate for the Simpelbuild concept (the Netlify site that keeps the list of approvals).

  python -I tools/deploy_gate.py            # live
  python -I tools/deploy_gate.py --draft    # test address

The website itself is on Vercel (https://simpelbuild-site.vercel.app) and is published by pushing to GitHub;
middleware.js there asks this gate who may come in. Only three things go to Netlify: the gate
(netlify/edge-functions/access.js), teaser.html (the hero-only copy of the page that a visitor without access
sees) and access-form.html. Run it again whenever the hero or the gate changes. Needs `netlify login` and npm.
"""
import os
import re
import shutil
import subprocess
import sys

SITE_FILE = '.gate-site-id'   # written once, when the Netlify site is created


def teaser(page):
    """Hero-only copy of the page. A visitor without access gets this, with the invitation (added by the access
    gate at the AA-GATE mark) after the hero. Nothing below the hero is in it."""
    s = open(page, encoding='utf-8').read()
    a = s.index('</section>', s.index('<section class="hero"')) + len('</section>')
    b = s.index('<div class="scrim"', a)   # the "What changed" drawer stays: the page script expects it
    s = s[:a] + '\n\n</main>\n\n<!--AA-GATE-->\n\n' + s[b:]
    # the first page script: keep the header, menu and drawer parts, drop the parts for sections that are gone
    q = s.index('  /* Quote form */')
    s = s[:q] + '})();\n' + s[s.index('</script>', q):]
    return s.replace('<head>', '<head>\n<base href="/">', 1)


if __name__ == '__main__':
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if '--teaser-only' in sys.argv:   # write teaser.html next to index.html, to look at it locally
        open(os.path.join(here, 'teaser.html'), 'w', encoding='utf-8').write(teaser(os.path.join(here, 'index.html')))
        sys.exit(0)
    netlify = shutil.which('netlify')
    if not netlify:
        sys.exit('netlify CLI not found: npm install -g netlify-cli')
    site = open(os.path.join(here, SITE_FILE), encoding='utf-8').read().strip()
    if not os.path.isdir(os.path.join(here, 'node_modules', '@netlify', 'blobs')):
        subprocess.run([shutil.which('npm'), 'install', '--no-audit', '--no-fund'], cwd=here, check=True)
    stage = os.path.join(here, '.deploy')
    toml = os.path.join(here, 'netlify.toml')
    shutil.rmtree(stage, ignore_errors=True)
    os.makedirs(stage)
    try:
        shutil.copy2(os.path.join(here, 'access-form.html'), stage)
        with open(os.path.join(stage, 'teaser.html'), 'w', encoding='utf-8') as t:
            t.write(teaser(os.path.join(here, 'index.html')))
        with open(os.path.join(stage, 'robots.txt'), 'w', encoding='utf-8') as t:
            t.write('User-agent: *\nDisallow: /\n')
        with open(toml, 'w', encoding='utf-8') as t:
            t.write('\n'.join((
                '# written by tools/deploy_gate.py on every publish',
                '[build]',
                '  publish = ".deploy"',
                '  command = ""',
                '  edge_functions = "netlify/edge-functions"',
                '[functions]',
                '  directory = ".deploy-no-functions"',
                '')))
        cmd = [netlify, 'deploy', '--site', site, '--message', 'simpelbuild gate']
        cmd += ['--alias', 'gate-test'] if '--draft' in sys.argv else ['--prod']
        subprocess.run(cmd, check=True, stdin=subprocess.DEVNULL, cwd=here)
    finally:
        shutil.rmtree(stage, ignore_errors=True)
        if os.path.exists(toml):
            os.remove(toml)
