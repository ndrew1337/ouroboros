"""Local contributor evidence. Actual checkout SPA and isolated test handlers, synthetic names only."""
import json, os
from pathlib import Path
from urllib.parse import urlparse
import pytest
from playwright.sync_api import expect
from tests import test_remote_engines_browser as eng
from tests.test_subscription_setup_browser import subscription_ui  # noqa:F401 fixture
from tests.test_subscription_role_routes_browser import role_ui
from tests.test_main_connection_choice_browser import real_settings
from tests.test_remote_engines_browser import engines_ui

def shots(page, target, prefix):
    out=Path(os.environ['PR_IMAGE_OUTPUT']);out.mkdir(parents=True,exist_ok=True)
    target.scroll_into_view_if_needed()
    page.wait_for_timeout(450)
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    target.screenshot(path=str(out / (prefix+'.png')), animations='disabled')

def test_projects(subscription_ui):
    ui=subscription_ui; page = ui['page']; new=os.environ['PR_STAGE']=='after'
    page.set_viewport_size({'width':1280,'height':820});page.emulate_media(color_scheme='light')
    # This first screenshot compares WebKit's real New project UI for the SAME synthetic inputs; native guest tests run separately.
    page.route('**/api/state*',lambda r:r.fulfill(json={'sha':'','supervisor_ready':True,'active_chat_activities':[],'projects':[], 'computers':{'this_computer':'Lab Mac','new_sessions':'','agents':{},'engines':[{'name':'lab','label':'Build lab','trusted':True,'enabled':True,'ui_origin':'https://lab.example','ui_binding':'fixture-link'}]}}))
    page.goto(ui['url']);page.locator('#nav-projects-add').click();box=page.locator('.new-project-dialog');expect(box).to_be_visible(); sel=box.locator('[data-np-where="engine:lab"]')
    assert not [p for p in ui['posts'] if p[0]=='/api/projects']
    if not new:
        expect(sel).to_have_count(0);shots(page,box,'projects-before');return
    expect(box.locator('[data-np-where="local"]')).to_have_attribute('aria-checked','true');expect(sel).to_be_visible();sel.click();expect(sel).to_have_attribute('aria-checked','true');expect(box.locator('[data-sp-primary]')).to_have_text('Open server');expect(box.locator('[data-np-engine]')).to_contain_text('lab.example');shots(page,box,'projects-after');page.set_viewport_size({'width':390,'height':844});page.emulate_media(color_scheme='dark');shots(page,box,'projects-after-narrow');assert not [p for p in ui['posts'] if p[0]=='/api/projects']

def test_deadlines(engines_ui, monkeypatch):
    from ouroboros import remote_identity, remote_engines
    ui=engines_ui;h=ui['host'];page=ui['page'];new=os.environ['PR_STAGE']=='after';monkeypatch.setattr(remote_identity,'this_computer_name',lambda:'Lab Mac');monkeypatch.delenv(remote_engines.TRUST_KEY,raising=False)
    data={eng.KEY:h.rows, remote_engines.TRUST_KEY:json.dumps({'vps':{'store':eng.STORE,'principal':eng.PRINCIPAL}})}; eng.main_choice._seed(ui,data)
    page.set_viewport_size({'width':1280,'height':820});page.emulate_media(color_scheme='light');eng.main_choice._open(ui,tab='engines/vps'); form=eng.settings_page(page,'engines/vps');expect(form.locator('[data-engine-accepts]')).to_be_visible(); row=form.locator('[data-engine-silent-row]')
    if not new:
        expect(row).to_have_count(0);shots(page,form.locator('[data-computer-use]'),'deadlines-before-card');return
    expect(row).to_be_visible();stop=row.locator('[data-engine-silent-policy="stop"]');finish=row.locator('[data-engine-silent-policy="finish_until"]');expect(stop).to_have_attribute('aria-checked','true');expect(finish).to_be_enabled();shots(page,form.locator('[data-computer-use]'),'deadlines-default-card');finish.click();row.locator('[data-engine-silent-duration]').select_option('3600');shots(page,row,'deadlines-after');row.locator('[data-engine-silent-save]').click();expect(row.locator('[data-engine-silent-result]')).to_contain_text('saved', ignore_case=True); eng.main_choice._open(ui,tab='engines/vps');expect(finish).to_have_attribute('aria-checked','true');assert row.locator('[data-engine-silent-duration]').input_value()=='3600';page.set_viewport_size({'width':390,'height':844});page.emulate_media(color_scheme='dark');shots(page,row,'deadlines-after-narrow');persisted=eng.main_choice._disk(ui)['OUROBOROS_ENGINE_SESSION_POLICIES']; assert (json.loads(persisted) if isinstance(persisted,str) else persisted)['vps']['duration_sec']==3600
