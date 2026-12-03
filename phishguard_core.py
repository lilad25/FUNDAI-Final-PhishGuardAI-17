"""Shared, offline URL and email-header feature extraction for PhishGuard AI."""
import re
import ipaddress
from urllib.parse import urlsplit
from email import policy
from email.parser import Parser
from email.utils import getaddresses
import pandas as pd

KEYWORDS = ('login','verify','account','secure','update','password','confirm','bank','signin','wallet','reset')
FEATURES = ['url_length','dot_count','hyphen_count','at_count','question_count','equal_count','slash_count','percent_count','digit_count','special_char_count','has_ip_address','hostname_dot_count','suspicious_keyword_count','host_length','path_length','has_userinfo','has_punycode']

def parse_url(value):
    raw = str(value).strip()
    if not raw or len(raw)>8192 or any(c.isspace() or ord(c)<32 for c in raw):
        raise ValueError('Enter one valid URL without spaces (maximum 8192 characters).')
    if '\\' in raw:
        raise ValueError('Backslashes are not supported; paste a standard HTTP(S) URL.')
    scheme = re.match(r'^([a-z][a-z0-9+.-]*)://', raw, re.I)
    if scheme and scheme.group(1).lower() not in ('http','https'):
        raise ValueError('Only HTTP(S) URLs or bare hostnames are supported.')
    parts = urlsplit(raw if scheme else ('http:'+raw if raw.startswith('//') else 'http://'+raw))
    host = (parts.hostname or '').lower().rstrip('.')
    if not host: raise ValueError('URL must contain a hostname.')
    try:
        ipaddress.ip_address(host); is_ip=True
    except ValueError:
        is_ip=False
        host=host.encode('idna').decode('ascii')
        if len(host)>253 or '.' not in host or any(not re.fullmatch(r'[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?', x) for x in host.split('.')):
            raise ValueError('Enter a valid public-style hostname or IP address.')
    port=parts.port
    # Scheme and www prefix are collection artifacts; preserve all other subdomains,
    # userinfo, non-default ports, path, query and fragment. No network access.
    norm_host=host
    while norm_host.startswith('www.') and norm_host.count('.')>=2 and not is_ip:
        norm_host=norm_host[4:]
    authority=('['+norm_host+']') if ':' in norm_host else norm_host
    if port is not None: authority += ':'+str(port)
    if '@' in parts.netloc: authority=parts.netloc.rsplit('@',1)[0]+'@'+authority
    normalized=authority+(parts.path or '/')
    if parts.query: normalized+='?'+parts.query
    if parts.fragment: normalized+='#'+parts.fragment
    return normalized, norm_host, parts, is_ip

def url_record(value):
    u, host, p, ip = parse_url(value)
    f=dict(url_length=len(u),dot_count=u.count('.'),hyphen_count=u.count('-'),at_count=u.count('@'),question_count=u.count('?'),equal_count=u.count('='),slash_count=u.count('/'),percent_count=u.count('%'),digit_count=sum(c.isdigit() for c in u),special_char_count=sum(not c.isalnum() for c in u),has_ip_address=int(ip),hostname_dot_count=host.count('.'),suspicious_keyword_count=sum(k in u.lower() for k in KEYWORDS),host_length=len(host),path_length=len(p.path or '/'),has_userinfo=int('@' in p.netloc),has_punycode=int('xn--' in host))
    return {'url':u, **f}

def analyze_url(value, model, threshold):
    try: rec=url_record(value)
    except (ValueError,UnicodeError,TypeError) as e: return 'INVALID INPUT','—',str(e)
    score=float(model.predict_proba(pd.DataFrame([rec]))[0,1])
    flags=[]
    if rec['has_ip_address']: flags.append('IP address used as hostname.')
    if rec['has_userinfo']: flags.append('User information / @ before hostname may obscure the destination.')
    if rec['url_length']>100: flags.append('Unusually long URL (over 100 characters).')
    if rec['hostname_dot_count']>3: flags.append('Many hostname components.')
    if rec['has_punycode']: flags.append('Internationalized hostname (Punycode); check for lookalikes.')
    if rec['suspicious_keyword_count']: flags.append('Contains account/security-related words; context matters.')
    if re.match(r'^http://',str(value).strip(),re.I): flags.append('Explicit HTTP: connection is not encrypted.')
    if not flags: flags.append('No predefined lexical warning signs detected; this does not establish safety.')
    flags.append('Indicators are heuristic observations, not explanations of the model coefficients.')
    label='PHISHING — predicted high risk' if score>=threshold else 'SAFE — predicted lower risk (not verified)'
    return label, f'{score:.2%} model score | threshold {threshold:.2%} (not calibrated)', '\n'.join('• '+x for x in flags)

def analyze_email_header(header):
    if not isinstance(header,str) or not header.strip() or len(header)>20000:
        return 'INVALID INPUT','—','Paste an anonymized header, maximum 20,000 characters.'
    try: msg=Parser(policy=policy.default).parsestr(header,headersonly=True)
    except Exception: return 'INVALID INPUT','—','Could not parse the header.'
    flags=[]; notes=[]; points=0; auth_states={}
    def domains(name):
        return [a.rsplit('@',1)[1].lower().rstrip('.') for _,a in getaddresses([str(x) for x in msg.get_all(name,[])]) if '@' in a]
    try: senders=domains('From'); replies=domains('Reply-To')
    except Exception: return 'INCONCLUSIVE','—','Sender fields could not be parsed reliably.'
    if len(senders)!=1 or len(msg.get_all('From',[]))!=1:
        flags.append('Missing or ambiguous From field.'); points+=2
    if senders and replies and any(x not in senders for x in replies):
        flags.append('Reply-To domain differs from From; legitimate services can also do this.'); points+=2
    auth='; '.join(str(x) for x in msg.get_all('Authentication-Results',[]))
    for method in ('spf','dkim','dmarc'):
        states=set(re.findall(r'\b'+method+r'\s*=\s*([a-z]+)',auth,re.I)); states={x.lower() for x in states}
        auth_states[method]=states
        if states & {'fail','softfail','permerror'}:
            flags.append(method.upper()+' reports failure or permanent error.'); points+=2
        elif states=={'pass'}: notes.append(method.upper()+' reports pass (unverified).')
        else: notes.append(method.upper()+' missing, ambiguous or inconclusive.')
    if points>=2: result='PHISHING — suspicious header indicators (rule-based)'
    elif all(s=={'pass'} for s in auth_states.values()): result='SAFE — no major header flags (not verified)'
    else: result='INCONCLUSIVE — insufficient authentication evidence'
    notes.append('Pasted Authentication-Results can be forged; this tool cannot independently verify SPF, DKIM or DMARC.')
    return result,f'{points} heuristic points (not a probability)','\n'.join('• '+x for x in flags+notes)

SAFE_HEADER='From: support@example.com\nReply-To: help@example.com\nAuthentication-Results: mx.example.com; spf=pass; dkim=pass; dmarc=pass\nSubject: Synthetic example'
RISK_HEADER='From: support@example.com\nReply-To: verification@example.org\nAuthentication-Results: mx.example.com; spf=fail; dkim=fail; dmarc=fail\nSubject: Synthetic example'

def build_demo(model, threshold):
    import gradio as gr
    def predict(value): return analyze_url(value,model,threshold)
    with gr.Blocks(title='PhishGuard AI',analytics_enabled=False) as demo:
        gr.Markdown('# 🛡️ PhishGuard AI\n### Phishing URL & Email Header Analyzer\nEducational risk screening • No automatic blocking')
        gr.Markdown('**Privacy:** Use public or synthetic examples only. Never paste confidential URLs, tokens, personal email headers or message bodies. A shared Gradio link uses third-party infrastructure.')
        with gr.Tab('URL Analyzer'):
            with gr.Row():
                with gr.Column():
                    u=gr.Textbox(label='URL',placeholder='https://example.com',lines=2)
                    b=gr.Button('Analyze URL',variant='primary')
                with gr.Column():
                    r=gr.Textbox(label='Model classification',interactive=False)
                    s=gr.Textbox(label='Phishing model score',interactive=False)
                    f=gr.Textbox(label='Observed warning signs',lines=7,interactive=False)
            b.click(predict,u,[r,s,f],api_name=False)
            u.submit(predict,u,[r,s,f],api_name=False)
            gr.ClearButton([u,r,s,f])
            gr.Examples([['https://www.google.com'],['https://www.wikipedia.org'],['https://github.com'],['http://192.0.2.10/verify-account']],u)
        with gr.Tab('Email Header Analyzer'):
            with gr.Row():
                with gr.Column():
                    h=gr.Textbox(label='Synthetic or anonymized header',lines=9)
                    hb=gr.Button('Analyze Header',variant='primary')
                with gr.Column():
                    hr=gr.Textbox(label='Rule-based assessment',interactive=False)
                    hs=gr.Textbox(label='Heuristic risk points',interactive=False)
                    hf=gr.Textbox(label='Header indicators',lines=8,interactive=False)
            hb.click(analyze_email_header,h,[hr,hs,hf],api_name=False)
            gr.ClearButton([h,hr,hs,hf])
            gr.Examples([[SAFE_HEADER],[RISK_HEADER]],h)
        with gr.Tab('About'):
            gr.Markdown("""### How it works
URL text → normalization → character TF-IDF + numerical URL features → Logistic Regression → thresholded prediction.\n\nEmail header → parsing → authentication and sender consistency rules → risk assessment.\n\nThe tool never visits submitted URLs or independently verifies email authentication. A SAFE prediction is not proof of safety. Model scores are not calibrated probabilities. False positives and false negatives are possible. No intentional persistent input storage; third-party infrastructure may process inputs.""")
    return demo
