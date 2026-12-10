// Configuração do Remotion Studio e do render pela linha de comando.
// Os scripts do Editor (ferramentas/renderizar.mjs e quadros.mjs) passam as opções direto.
import { Config } from "@remotion/cli/config";

Config.setVideoImageFormat("jpeg");
Config.setOverwriteOutput(true);
Config.setCachingEnabled(false); // sem cache do empacotador: economiza ~200 MB por projeto
