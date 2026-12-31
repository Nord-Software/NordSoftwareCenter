// SPDX-License-Identifier: BSD-3-Clause
#define main app_center_program_main
#include "../src/main.cpp"
#undef main
#include "preferences_fixture.h"
#include <ui/test_input.h>
#include <cassert>
#include <type_traits>

namespace
{
template <typename T>
T* findControl(ui::View* root, const std::string& text = {})
{
    if (!root->isVisible())
    {
        return nullptr;
    }
    if (auto* control = dynamic_cast<T*>(root))
    {
        if constexpr (std::is_same_v<T, ui::Label>)
        {
            if (control->text() == text)
            {
                return control;
            }
        }
        else
        {
            return control;
        }
    }
    for (const auto& child : root->children())
    {
        if (auto* found = findControl<T>(child.get(), text))
        {
            return found;
        }
    }
    return nullptr;
}

void click(ui::Window& window, ui::View* control)
{
    assert(control);
    const auto bounds = control->geometry();
    const auto point = control->mapToWindow({bounds.width / 2, bounds.height / 2});
    ui::TestInput::click(window, point);
}
}

int main(int argc, char** argv)
{
    isolatePreferences("native_catalog");
    ui::Application app(argc, argv, ui::Application::Platform::Headless);
    AppCenter store(app, false, false, true);
    store.show();
    auto& window = store.window();
    base::Timer poll(&app.loop());
    int stage = 0;
    int ticks = 0;
    const bool denied = argc > 1 && std::string_view(argv[1]) == "--denied";
    poll.onTimeout = [&]
    {
        window.grab();
        auto* content = window.contentView();
        if (++ticks > 160)
        {
            std::cerr << "Catalog timeout at stage " << stage << '\n';
            app.quit(1);
            return;
        }
        if (stage == 0 && findControl<ui::Label>(content, "1 installed applications"))
        {
            click(window, findControl<ui::Label>(content, "Catalog"));
            stage = 1;
        }
        else if (stage == 1 && findControl<ui::Label>(content, "Nord Write"))
        {
            click(window, findControl<ui::DialogButton>(content));
            stage = 2;
        }
        else if (stage == 2 && findControl<ui::Label>(content, "Waiting for protected review…"))
        {
            assert(!findControl<ui::DialogButton>(content));
            stage = 3;
        }
        else if (stage == 3)
        {
            const auto message = denied ? "Installation or publication did not complete."
                                        : "Installed · Available in the Dashboard";
            if (findControl<ui::Label>(content, message))
            {
                assert(!findControl<ui::DialogButton>(content));
                app.quit();
            }
        }
    };
    poll.start(75ms);
    return app.run();
}
