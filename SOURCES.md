# Source and authorization declaration
This one exercise, its code, business scenario, seed fixtures, task text, verifier and reference solution were created specifically for ClawHunt order #22529. The project uses AI-assisted implementation and separate verification. It does not claim to originate from a real campus, employer, or a human-written legacy codebase. All equipment names, identifiers, dates, occupancy and sample reservations are synthetic. No private customer or user code, photographs/audio, personal names, production data or working credentials are included.

Subject to applicable third-party dependency licenses, the newly authored software is offered under the MIT license in LICENSE; original task and explanatory prose are additionally offered under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). These grants allow use, adaptation, redistribution, commercial use, AI model training and evaluation. Retain the applicable copyright/attribution notices and preserve the licenses of dependencies. No third-party dependencies are relicensed as part of this project. Neither a proprietary dataset nor paid/downloaded asset is bundled.

## Direct third-party software
Declared exact versions in the project POMs and npm lockfile:
- Spring Boot 3.5.11, Spring Cloud 2025.0.1 release train / Spring Cloud Gateway 4.3.3 (Apache-2.0). Upstream: https://github.com/spring-projects/spring-boot and https://github.com/spring-cloud/spring-cloud-gateway. Compatibility: https://spring.io/projects/spring-cloud/
- H2 Database 2.3.232 (resolved from Spring Boot dependency management), upstream https://github.com/h2database/h2database, dual MPL-2.0/EPL-1.0 as stated by its resolved POM.
- Vue 3.5.13 and Vite 6.2.5 (MIT); https://github.com/vuejs/core and https://github.com/vitejs/vite.
- @vitejs/plugin-vue 5.2.3 (MIT); https://github.com/vitejs/vite-plugin-vue.
- TypeScript 5.7.3 (Apache-2.0); https://github.com/microsoft/TypeScript.
- vue-tsc 2.2.8 (MIT); https://github.com/vuejs/language-tools.
- @types/node 22.13.14 (MIT); https://github.com/DefinitelyTyped/DefinitelyTyped.
- Verifier: Python standard library (PSF license) and Playwright (Apache-2.0, https://github.com/microsoft/playwright). Browser binary is an external prerequisite, not bundled.
- Maven, Java, Node and Docker base images are external build/runtime prerequisites. Their components retain upstream licenses: https://maven.apache.org/ , https://adoptium.net/ , https://nodejs.org/ , https://hub.docker.com/_/nginx .

No third-party dependency source or binaries are bundled; dependency resolution uses the public Maven and npm repositories. Frontend lockfile pins the resolved package versions and license metadata; Maven POMs pin the Boot parent/Cloud BOM; see evidence/implementation/resolved-dependency-manifest.json for Maven GAVs/checksums and actual npm packages/license metadata. Images referenced by Compose/Dockerfiles are built/downloaded separately. The project uses only original text, CSS, layout and fictional data; no external artwork/fonts downloaded.

## Evidence and reproducibility
The actual verification commands, raw outputs and environment are in evidence/ after runs. Any unrun configuration is labeled explicitly; CI workflow is provided for clean Docker Compose verification, not itself proof a run succeeded.
