// Lançador do Hoquei Manager 2026/27.
// Guarda o jogo (incluído dentro do .exe) numa pasta da aplicação e abre-o
// numa janela própria do Microsoft Edge, sem barras de endereço nem separadores.
using System;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Windows.Forms;
using Microsoft.Win32;

[assembly: AssemblyTitle("Hoquei Manager 2026/27")]
[assembly: AssemblyProduct("Hoquei Manager 2026/27")]
[assembly: AssemblyCompany("Marco Talhadas")]
[assembly: AssemblyVersion("5.23.0.0")]
[assembly: AssemblyFileVersion("5.23.0.0")]

static class HoqueiManager
{
    [STAThread]
    static void Main()
    {
        try
        {
            string page = ExtractGame();
            string url = new Uri(page).AbsoluteUri;
            string edge = FindEdge();
            if (edge != null)
            {
                Process.Start(new ProcessStartInfo(edge,
                    "--app=\"" + url + "\" --window-size=1440,900 --start-maximized") { UseShellExecute = false });
            }
            else
            {
                // Sem Edge: abre no navegador predefinido.
                Process.Start(new ProcessStartInfo(page) { UseShellExecute = true });
            }
        }
        catch (Exception error)
        {
            MessageBox.Show("Não foi possível abrir o Hoquei Manager.\n\n" + error.Message,
                "Hoquei Manager", MessageBoxButtons.OK, MessageBoxIcon.Error);
        }
    }

    static string ExtractGame()
    {
        string folder = Path.Combine(
            Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "Hoquei Manager");
        Directory.CreateDirectory(folder);
        string page = Path.Combine(folder, "Hoquei Manager.html");

        byte[] game;
        using (Stream resource = Assembly.GetExecutingAssembly().GetManifestResourceStream("jogo.html"))
        using (var buffer = new MemoryStream())
        {
            resource.CopyTo(buffer);
            game = buffer.ToArray();
        }
        // Só reescreve quando o jogo dentro do .exe é diferente (por exemplo, depois de uma atualização).
        if (!File.Exists(page) || !File.ReadAllBytes(page).SequenceEqual(game))
            File.WriteAllBytes(page, game);
        return page;
    }

    static string FindEdge()
    {
        foreach (RegistryKey root in new[] { Registry.CurrentUser, Registry.LocalMachine })
        {
            using (RegistryKey key = root.OpenSubKey(@"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\msedge.exe"))
            {
                string path = key == null ? null : key.GetValue(null) as string;
                if (!string.IsNullOrEmpty(path) && File.Exists(path)) return path;
            }
        }
        foreach (Environment.SpecialFolder place in new[] {
            Environment.SpecialFolder.ProgramFilesX86, Environment.SpecialFolder.ProgramFiles })
        {
            string path = Path.Combine(Environment.GetFolderPath(place), @"Microsoft\Edge\Application\msedge.exe");
            if (File.Exists(path)) return path;
        }
        return null;
    }
}




















































