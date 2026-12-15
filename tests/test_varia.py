# -*- coding: utf8 -*-

from __future__ import unicode_literals

import pytest
from jinja2 import Environment, PackageLoader, StrictUndefined
from pyramid import testing

from pyoes import includeme


class TestIncludeMe:

    def test_includeme(self):
        config = testing.setUp()
        includeme(config)
        del config


class TestHeaderNavActions:

    @pytest.fixture
    def environment(self):
        return Environment(
            loader=PackageLoader("pyoes", "templates"),
            undefined=StrictUndefined,
            autoescape=True,
        )

    @pytest.mark.parametrize(
        "context",
        [
            {},
            {"nav_actions": []},
            {
                "login_nav": [("Aanmelden", "/login")],
                "login_sub_nav": [("Afmelden", "/logout")],
            },
        ],
    )
    def test_no_actions(self, environment, context):
        html = environment.get_template("pyoes/header.jinja2").render(**context)
        assert "oe-navigation__actions" not in html
        assert "Aanmelden" not in html
        assert "Afmelden" not in html

    @pytest.mark.parametrize(
        "context",
        [
            {},
            {
                "request": {
                    "user": None,
                    "authenticated_userid": None,
                }
            },
            {
                "request": {
                    "user": {"actor": {"omschrijving": "Account name"}},
                    "authenticated_userid": "username",
                }
            },
        ],
    )
    def test_actions_ignore_login_state(self, environment, context):
        html = environment.get_template("pyoes/header.jinja2").render(
            nav_actions=[("Contact", "/contact"), ("Help & support", "/help")],
            **context,
        )
        assert "oe-navigation__actions" in html
        assert 'href="/contact">Contact</a>' in html
        assert 'href="/help">Help &amp; support</a>' in html
        assert "Account name" not in html
        assert "username" not in html

    def test_actions_block_override(self, environment):
        template = environment.from_string(
            '{% extends "pyoes/header.jinja2" %}'
            "{% block nav_actions %}<button>Help</button>{% endblock %}"
        )
        html = template.render(main_nav=[("info", "Info", "/info")])
        assert "<button>Help</button>" in html

    def test_mobile_menu(self, environment):
        html = environment.get_template("pyoes/header.jinja2").render(
            header_links=[("External", "/external", "External site")],
            dropdown_main_nav=[("more", "More", [("help", "Help", "/help")])],
            nav_actions=[("Contact", "/contact")],
        )
        assert '<details class="oe-navigation__menu">' in html
        assert '<summary class="oe-navigation__toggle">' in html
        assert 'vl-vi-menu" aria-hidden="true"' in html
        assert "oe-navigation__header-link" in html
        assert html.count('href="/external"') == 2  # right of title + mobile menu
        assert 'href="/help"' in html
        assert 'href="/contact"' in html


class TestHeaderBand:

    @pytest.fixture
    def environment(self):
        return Environment(
            loader=PackageLoader("pyoes", "templates"),
            undefined=StrictUndefined,
            autoescape=True,
        )

    def render(self, environment, **context):
        return environment.get_template("pyoes/header.jinja2").render(**context)

    def test_themed_band_with_context_and_title(self, environment):
        html = self.render(
            environment, active_title="Mijn erkenning", home_link="/app/"
        )
        assert "vl-application-header--themed oe-header" in html
        assert '<p class="oe-header__context">Onroerend Erfgoed</p>' in html
        assert '<a class="vl-link" href="/app/">Mijn erkenning</a>' in html

    def test_context_can_be_changed_or_hidden(self, environment):
        assert "Andere context" in self.render(
            environment, header_context="Andere context"
        )
        assert "oe-header__context" not in self.render(environment, header_context=None)

    def test_home_moves_to_breadcrumb(self, environment):
        html = self.render(
            environment,
            home_link="/app/",
            main_nav=[("home", "Home", "/app/"), ("info", "Info", "/app/info")],
        )
        assert 'class="vl-breadcrumb"' in html
        assert 'oe-breadcrumb__home" href="/app/">' in html
        assert "vl-vi-places-home" in html
        assert 'href="/app/info">Info</a>' in html
        assert html.count('href="/app/"') == 2  # title and breadcrumb only

    def test_breadcrumbs(self, environment):
        html = self.render(
            environment,
            breadcrumbs=[("Dossiers", "/dossiers"), ("Dossier 6", None)],
        )
        assert (
            '<a class="vl-breadcrumb__list__item__cta" href="/dossiers">Dossiers</a>'
            in html
        )
        assert "vl-breadcrumb__list__item--deactivated" in html
        assert (
            '<span class="vl-breadcrumb__list__item__cta" aria-current="page">Dossier 6</span>'
            in html
        )

    def test_breadcrumb_block_override(self, environment):
        template = environment.from_string(
            '{% extends "pyoes/header.jinja2" %}' "{% block breadcrumb %}{% endblock %}"
        )
        assert "vl-breadcrumb" not in template.render()

    def test_no_nav_by_default(self, environment):
        assert "oe-navigation" not in self.render(environment)

    def test_no_nav_when_only_home(self, environment):
        html = self.render(environment, main_nav=[("home", "Home", "/")])
        assert "oe-navigation" not in html

    def test_header_links_right_of_title(self, environment):
        html = self.render(
            environment,
            header_links=[("Downloads", "/downloads", "Ga naar de downloads")],
        )
        links = html.split('class="oe-header__links"')[1].split("</nav>")[0]
        assert 'href="/downloads"' in links
        assert (
            'class="vl-application-header__sub__action oe-navigation__header-link"'
            in html
        )

    def test_no_header_links_nav_without_links(self, environment):
        assert "oe-header__links" not in self.render(environment)

    def test_breadcrumb_actions_block(self, environment):
        template = environment.from_string(
            '{% extends "pyoes/header.jinja2" %}'
            '{% block breadcrumb_actions %}<form role="search"></form>{% endblock %}'
        )
        html = template.render()
        assert html.index('<form role="search">') < html.index("<header")

    def test_mobile_panel(self, environment):
        html = self.render(
            environment,
            active_title="Inventaris",
            main_nav=[("erfgoedobjecten", "Erfgoedobject", "/eo")],
            header_links=[("Downloads", "/downloads", "Ga naar de downloads")],
        )
        assert "oe-navigation__toggle-close" in html
        assert "vl-vi-close" in html
        assert "oe-navigation__panel-header" not in html
        assert html.count("Inventaris") == 1  # title is not repeated in the menu
        assert "oe-navigation__header-links" in html

    def test_no_header_links_group_without_links(self, environment):
        html = self.render(environment, main_nav=[("info", "Info", "/info")])
        assert "oe-navigation__header-links" not in html

    def test_breadcrumb_follows_active_main_nav(self, environment):
        html = self.render(
            environment,
            active_main_nav="info",
            main_nav=[("home", "Home", "/"), ("info", "<b>Info</b>", "/info")],
        )
        crumb = '<span class="vl-breadcrumb__list__item__cta" aria-current="page">Info</span>'
        assert crumb in html

    def test_breadcrumb_follows_active_dropdown_item(self, environment):
        html = self.render(
            environment,
            active_main_nav="help",
            dropdown_main_nav=[("more", "More", [("help", "Help", "/help")])],
        )
        assert 'aria-current="page">Help</span>' in html

    @pytest.mark.parametrize("active", ["home", "unknown"])
    def test_breadcrumb_only_home(self, environment, active):
        html = self.render(
            environment,
            active_main_nav=active,
            main_nav=[("home", "Home", "/"), ("info", "Info", "/info")],
        )
        assert "vl-breadcrumb__list__item--deactivated" not in html

    def test_explicit_breadcrumbs_win(self, environment):
        html = self.render(
            environment,
            active_main_nav="info",
            main_nav=[("info", "Info", "/info")],
            breadcrumbs=[("Info", "/info"), ("Detail", None)],
        )
        assert '<a class="vl-breadcrumb__list__item__cta" href="/info">Info</a>' in html
        assert 'aria-current="page">Detail</span>' in html
        assert 'aria-current="page">Info</span>' not in html

    def test_breadcrumb_macro(self, environment):
        html = environment.from_string(
            "{% from 'pyoes/macros.jinja2' import render_breadcrumbs %}"
            "{{ render_breadcrumbs([('A', '/a'), ('B', None)], '/app/') }}"
        ).render()
        assert 'oe-breadcrumb__home" href="/app/"' in html
        assert 'href="/a">A</a>' in html
        assert 'aria-current="page">B</span>' in html
