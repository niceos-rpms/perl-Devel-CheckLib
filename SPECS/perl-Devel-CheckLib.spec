# RU: Опциональные тесты (по умолчанию включены, как в исходном spec: bcond_with).
# EN: Optional tests (enabled by default, as in the original spec: bcond_with).
%bcond_with perl_Devel_CheckLib_enables_optional_test

Name:           perl-Devel-CheckLib
Version:        1.16
Release:        1%{?dist}
Summary:        Check for the presence of libraries and header files for Perl modules
Summary(ru):    Проверка наличия библиотек и заголовочных файлов для модулей Perl
License:        GPL-1.0-or-later OR Artistic-1.0-Perl
URL:            https://metacpan.org/release/Devel-CheckLib
Source0:        https://cpan.metacpan.org/modules/by-module/Devel/Devel-CheckLib-%{version}.tar.gz
BuildArch:      noarch

Packager:       NICE SOFT GROUP LLC (ООО "НАЙС СОФТ ГРУПП") 5024245440 <niceos@ncsgp.ru>
Vendor:         NiceSOFT
Distribution:   NiceOS.Core
BugURL:         https://bugs.niceos.ru/
VCS:            https://specs.niceos.ru/rmps/%{name}

# RU: Удалён Group (канон NiceOS).
# EN: Group removed (NiceOS canon).

BuildRequires:  coreutils
BuildRequires:  gcc
BuildRequires:  make
BuildRequires:  perl
BuildRequires:  perl(Config)
BuildRequires:  perl(ExtUtils::MakeMaker)
BuildRequires:  perl(blib)
BuildRequires:  perl(Capture::Tiny)
BuildRequires:  perl(Cwd)
BuildRequires:  perl(Exporter)
BuildRequires:  perl(File::Spec)
BuildRequires:  perl(File::Spec::Functions)
BuildRequires:  perl(File::Temp) >= 0.16
BuildRequires:  perl(IO::File)
BuildRequires:  perl(lib)
BuildRequires:  perl(Test::More) >= 0.88
BuildRequires:  perl(Text::ParseWords)

%if %{with perl_Devel_CheckLib_enables_optional_test}
BuildRequires:  perl(Mock::Config)
%endif

# RU: perl наследует compiler flags, с которыми был собран, поэтому на hardened-системах может понадобиться.
# EN: perl inherits the compiler flags it was built with, so hardened systems may require this.
# Requires:       redhat-rpm-config

# RU: Фильтруем provides из бандлённых для тестов модулей в libexec.
# EN: Filter provides from modules bundled for tests in libexec.
%global __provides_exclude_from %{?__provides_exclude_from:%{__provides_exclude_from}|}^%{_libexecdir}

%description
Devel::CheckLib is a Perl module that checks whether a particular C library and
its headers are available.

%description -l ru
Devel::CheckLib — Perl-модуль для проверки наличия C-библиотеки и её
заголовочных файлов.

%package        tests
Summary:        Tests for the %{name} package
Summary(ru):    Тесты для пакета %{name}
BuildArch:      noarch
Requires:       %{name} = %{?epoch:%{epoch}:}%{version}-%{release}
Requires:       gcc
Requires:       perl-Test-Harness
%if %{with perl_Devel_CheckLib_enables_optional_test}
Requires:       perl(Mock::Config)
%endif

%description -n %{name}-tests
Test files from %{name}, used to verify the correctness of the main package.

%description -l ru -n %{name}-tests
Подпакет tests содержит тестовые файлы для %{name}, которые используются для
проверки корректности работы основного пакета.

%prep
%autosetup -n Devel-CheckLib-%{version}

# RU: Нормализуем shebang в тестах и помогаем генераторам распознать Perl-скрипты.
# EN: Normalize test shebangs and help generators recognize Perl scripts.
for F in t/*.t; do
    perl -i -MConfig -ple 'print $Config{startperl} if $. == 1 && !s{\A#!.*perl\b}{$Config{startperl}}' "$F"
    chmod +x "$F"
done

%build
PERL_MM_USE_DEFAULT=1 \
%{__perl} Makefile.PL \
    INSTALLDIRS=vendor \
    NO_PACKLIST=1 \
    NO_PERLLOCAL=1

%make_build

%install
%make_install
%perl_process_packlist
%perl_gen_filelist
%{_fixperms} -c %{buildroot}

# RU: Установка тестов в отдельный подпакет tests.
# EN: Install tests into a separate tests subpackage.
mkdir -p %{buildroot}%{_libexecdir}/%{name}
cp -a t %{buildroot}%{_libexecdir}/%{name}

# RU: Убираем -Mblib из теста cmdline-LIBS-INC.t, чтобы он работал из установленного окружения.
# EN: Drop -Mblib from cmdline-LIBS-INC.t so it works from the installed environment.
perl -i -ne 'print $_ unless m{\Q'-Mblib'\E}' %{buildroot}%{_libexecdir}/%{name}/t/cmdline-LIBS-INC.t

cat > %{buildroot}%{_libexecdir}/%{name}/test << 'EOF'
#!/bin/bash
set -e
# RU: Некоторые тесты пишут во временные файлы/каталоги — запускаем из writable директории.
# EN: Some tests write into temporary files/directories — run from a writable directory.
DIR=$(mktemp -d)
pushd "$DIR" >/dev/null
cp -a %{_libexecdir}/%{name}/* ./
prove -I . -j "$(getconf _NPROCESSORS_ONLN)"
popd >/dev/null
rm -rf "$DIR"
EOF
chmod +x %{buildroot}%{_libexecdir}/%{name}/test

%check
export HARNESS_OPTIONS=j$(perl -e 'if ($ARGV[0] =~ /.*-j([0-9][0-9]*).*/) {print $1} else {print 1}' -- '%{?_smp_mflags}')
make test

%files -f %{name}.files
%doc CHANGES README TODO
%{_bindir}/use-devel-checklib

%files -n %{name}-tests
%{_libexecdir}/%{name}

%changelog
* Mon Jan 19 2026 NiceOS Team <niceos@ncsgp.ru> - 1.16-1
- Initial build for NiceOS (Первая сборка для НАЙС.ОС)
