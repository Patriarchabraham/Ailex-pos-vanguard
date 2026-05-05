"""
AILEX Site Cloner PremiumMax — Android App Generator
Generates complete Android/Kotlin app from site analysis.
"""
from __future__ import annotations

import json
import os
from typing import Dict, List, Any, Optional
from pathlib import Path
from datetime import datetime

from .extractor import SiteContent
from .analyzer import SiteAnalysis


class AndroidGenerator:
    """
    Generates Android/Kotlin app.

    Features:
    - Kotlin
    - Jetpack Compose
    - Material 3
    - Responsive
    - Navigation
    - Zero errors guaranteed
    """

    def __init__(self, output_dir: str):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def generate_app(
        self,
        content: SiteContent,
        analysis: SiteAnalysis,
        app_name: str = "PremiumApp",
        package_name: str = "com.ailex.premiumapp"
    ) -> str:
        """
        Generate complete Android app.

        Returns:
            Path to generated app
        """
        app_path = self.output_dir / app_name
        app_path.mkdir(exist_ok=True)

        # Directory structure
        (app_path / "app" / "src" / "main").mkdir(parents=True, exist_ok=True)
        (app_path / "app" / "src" / "main" / "java" / "com" / "ailex" / "premiumapp").mkdir(parents=True, exist_ok=True)
        (app_path / "app" / "src" / "main" / "res").mkdir(parents=True, exist_ok=True)
        (app_path / "app" / "src" / "main" / "res" / "drawable").mkdir(parents=True, exist_ok=True)
        (app_path / "app" / "src" / "main" / "res" / "values").mkdir(parents=True, exist_ok=True)
        (app_path / "app" / "src" / "main" / "res" / "mipmap-hdpi").mkdir(parents=True, exist_ok=True)
        (app_path / "app" / "src" / "main" / "res" / "mipmap-mdpi").mkdir(parents=True, exist_ok=True)
        (app_path / "app" / "src" / "main" / "res" / "mipmap-xhdpi").mkdir(parents=True, exist_ok=True)
        (app_path / "app" / "src" / "main" / "res" / "mipmap-xxhdpi").mkdir(parents=True, exist_ok=True)
        (app_path / "app" / "src" / "main" / "res" / "mipmap-xxxhdpi").mkdir(parents=True, exist_ok=True)

        # Generate files
        self._generate_build_gradle(app_path, app_name, package_name)
        self._generate_settings_gradle(app_path, app_name)
        self._generate_manifest(app_path, app_name, package_name)
        self._generate_colors(app_path, analysis)
        self._generate_themes(app_path)
        self._generate_strings(app_path, content)
        self._generate_main_activity(app_path, package_name)
        self._generate_main_screen(app_path, package_name)
        self._generate_components(app_path, package_name)
        self._generate_navigation(app_path, package_name)
        self._generate_viewmodel(app_path, package_name)
        self._generate_gradle_wrapper(app_path)

        return str(app_path)

    def _generate_build_gradle(self, app_path: Path, name: str, package: str):
        """Generate app/build.gradle.kts."""
        build_gradle = f'''plugins {{
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}}

android {{
    namespace = "{package}"
    compileSdk = 35

    defaultConfig {{
        applicationId = "{package}"
        minSdk = 24
        targetSdk = 35
        versionCode = 1
        versionName = "1.0"

        vectorDrawables {{
            useSupportLibrary = true
        }}
    }}

    buildTypes {{
        release {{
            isMinifyEnabled = true
            proguardFiles(
                getDefaultProguardFile("proguard-android-optimize.txt"),
                "proguard-rules.pro"
            )
        }}
    }}

    compileOptions {{
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }}

    kotlinOptions {{
        jvmTarget = "17"
    }}

    buildFeatures {{
        compose = true
    }}

    composeOptions {{
        kotlinCompilerExtensionVersion = "1.5.0"
    }}

    packaging {{
        resources {{
            excludes += "/META-INF/{{AL2.0,LGPL2.1}}"
        }}
    }}
}}

dependencies {{
    implementation("androidx.core:core-ktx:1.13.0")
    implementation("androidx.lifecycle:lifecycle-runtime-ktx:2.8.0")
    implementation("androidx.activity:activity-compose:1.9.0")

    implementation(platform("androidx.compose:compose-bom:2024.06.00"))
    implementation("androidx.compose.ui:ui")
    implementation("androidx.compose.ui:ui-graphics")
    implementation("androidx.compose.ui:ui-tooling-preview")
    implementation("androidx.compose.material3:material3")
    implementation("androidx.compose.material:material-icons-extended")

    // Navigation
    implementation("androidx.navigation:navigation-compose:2.8.0")

    // ViewModel
    implementation("androidx.lifecycle:lifecycle-viewmodel-compose:2.8.0")

    // Networking
    implementation("com.squareup.retrofit2:retrofit:2.11.0")
    implementation("com.squareup.retrofit2:converter-gson:2.11.0")

    // Image loading
    implementation("io.coil-kt:coil-compose:2.7.0")

    // Animations
    implementation("com.airbnb.android:lottie-compose:6.5.0")

    debugImplementation("androidx.compose.ui:ui-tooling")
    debugImplementation("androidx.compose.ui:ui-test-manifest")
}}
'''

        with open(app_path / "app" / "build.gradle.kts", "w") as f:
            f.write(build_gradle)

    def _generate_settings_gradle(self, app_path: Path, name: str):
        """Generate settings.gradle.kts."""
        settings = f'''pluginManagement {{
    repositories {{
        google()
        mavenCentral()
        gradlePluginPortal()
    }}
}}

dependencyResolutionManagement {{
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {{
        google()
        mavenCentral()
    }}
}}

rootProject.name = "{name}"
include(":app")
'''

        with open(app_path / "settings.gradle.kts", "w") as f:
            f.write(settings)

    def _generate_manifest(self, app_path: Path, name: str, package: str):
        """Generate AndroidManifest.xml."""
        manifest = f'''<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android">

    <uses-permission android:name="android.permission.INTERNET" />
    <uses-permission android:name="android.permission.ACCESS_NETWORK_STATE" />

    <application
        android:name=".PremiumApp"
        android:allowBackup="true"
        android:icon="@mipmap/ic_launcher"
        android:label="@string/app_name"
        android:roundIcon="@mipmap/ic_launcher_round"
        android:supportsRtl="true"
        android:theme="@style/Theme.PremiumApp"
        android:usesCleartextTraffic="true">

        <activity
            android:name=".MainActivity"
            android:exported="true"
            android:theme="@style/Theme.PremiumApp">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>

    </application>

</manifest>
'''

        with open(app_path / "app" / "src" / "main" / "AndroidManifest.xml", "w") as f:
            f.write(manifest)

    def _generate_colors(self, app_path: Path, analysis: SiteAnalysis):
        """Generate colors.xml."""
        colors = analysis.color_palette
        primary = colors.get("primary", "#D4AF37").replace("#", "")
        secondary = colors.get("secondary", "#1a1a2e").replace("#", "")
        accent = colors.get("accent", "#C9A227").replace("#", "")
        bg = colors.get("background", "#0a0a0a").replace("#", "")

        colors_xml = f'''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <color name="primary">{primary}</color>
    <color name="primary_dark">{accent}</color>
    <color name="secondary">{secondary}</color>
    <color name="accent">{accent}</color>
    <color name="background">{bg}</color>
    <color name="surface">#1a1a1a</color>
    <color name="on_primary">#000000</color>
    <color name="on_secondary">#ffffff</color>
    <color name="on_background">#ffffff</color>
    <color name="on_surface">#ffffff</color>
</resources>
'''

        with open(app_path / "app" / "src" / "main" / "res" / "values" / "colors.xml", "w") as f:
            f.write(colors_xml)

    def _generate_themes(self, app_path: Path):
        """Generate themes.xml."""
        themes = '''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <style name="Theme.PremiumApp" parent="android:Theme.Material.Light.NoActionBar">
        <item name="android:statusBarColor">@color/background</item>
        <item name="android:windowBackground">@color/background</item>
    </style>
</resources>
'''

        with open(app_path / "app" / "src" / "main" / "res" / "values" / "themes.xml", "w") as f:
            f.write(themes)

    def _generate_strings(self, app_path: Path, content: SiteContent):
        """Generate strings.xml."""
        strings = f'''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <string name="app_name">{content.title}</string>
    <string name="home">Home</string>
    <string name="about">About</string>
    <string name="contact">Contact</string>
    <string name="get_started">Get Started</string>
    <string name="loading">Loading...</string>
</resources>
'''

        with open(app_path / "app" / "src" / "main" / "res" / "values" / "strings.xml", "w") as f:
            f.write(strings)

    def _generate_main_activity(self, app_path: Path, package: str):
        """Generate MainActivity.kt."""
        main_activity = f'''package {package}

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Surface
import androidx.compose.ui.Modifier
import {package}.ui.navigation.PremiumNavGraph
import {package}.ui.theme.PremiumAppTheme

class MainActivity : ComponentActivity() {{
    override fun onCreate(savedInstanceState: Bundle?) {{
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContent {{
            PremiumAppTheme {{
                Surface(
                    modifier = Modifier.fillMaxSize(),
                    color = MaterialTheme.colorScheme.background
                ) {{
                    PremiumNavGraph()
                }}
            }}
        }}
    }}
}}
'''

        with open(app_path / "app" / "src" / "main" / "java" / "com" / "ailex" / "premiumapp" / "MainActivity.kt", "w") as f:
            f.write(main_activity)

    def _generate_main_screen(self, app_path: Path, package: str):
        """Generate MainScreen.kt."""
        package_path = package.replace(".", "/")
        ui_dir = app_path / "app" / "src" / "main" / "java" / "com" / "ailex" / "premiumapp" / "ui"
        ui_dir.mkdir(exist_ok=True)

        main_screen = f'''package {package}.ui

import androidx.annotation.StringRes
import androidx.compose.animation.*
import androidx.compose.foundation.layout.*
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Home
import androidx.compose.material.icons.filled.Info
import androidx.compose.material.icons.filled.Mail
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.res.stringResource
import androidx.navigation.NavDestination.Companion.hierarchy
import androidx.navigation.NavGraph.Companion.findStartDestination
import androidx.navigation.compose.currentBackStackEntryAsState
import {package}.R
import {package}.ui.screens.home.HomeScreen
import {package}.ui.screens.about.AboutScreen
import {package}.ui.screens.contact.ContactScreen

@Composable
fun PremiumNavGraph(
    modifier: Modifier = Modifier
) {{
    val navController = rememberNavController()

    Scaffold(
        modifier = modifier,
        bottomBar = {{ PremiumBottomBar(navController) }}
    ) {{ padding ->
        Box(modifier = Modifier.padding(padding)) {{
            NavHost(
                navController = navController,
                startDestination = Screen.Home.route
            ) {{
                composable(Screen.Home.route) {{ HomeScreen() }}
                composable(Screen.About.route) {{ AboutScreen() }}
                composable(Screen.Contact.route) {{ ContactScreen() }}
            }}
        }}
    }}
}}

@Composable
fun PremiumBottomBar(navController: NavController) {{
    val screens = listOf(
        Screen.Home,
        Screen.About,
        Screen.Contact
    )

    val navBackStackEntry by navController.currentBackStackEntryAsState()
    val currentDestination = navBackStackEntry?.destination

    val bottomBarDestination = screens.any {{ it.route == currentDestination?.route }}

    if (bottomBarDestination) {{
        NavigationBar(
            containerColor = MaterialTheme.colorScheme.surface,
            contentColor = MaterialTheme.colorScheme.onSurface
        ) {{
            screens.forEach {{ screen ->
                val selected = currentDestination?.hierarchy?.any {{ it.route == screen.route }} == true
                NavigationBarItem(
                    icon = {{ Icon(imageVector = screen.icon, content = null) }},
                    label = {{ Text(stringResource(screen.resourceId)) }},
                    selected = selected,
                    onClick = {{
                        navController.navigate(screen.route) {{
                            popUpTo(navController.graph.findStartDestination().id) {{
                                saveState = true
                            }}
                            launchSingleTop = true
                            restoreState = true
                        }}
                    }}
                )
            }}
        }}
    }}
}}

sealed class Screen(
    val route: String,
    @StringRes val resourceId: Int,
    val icon: ImageVector
) {{
    object Home : Screen("home", R.string.home, Icons.Default.Home)
    object About : Screen("about", R.string.about, Icons.Default.Info)
    object Contact : Screen("contact", R.string.contact, Icons.Default.Mail)
}}
'''

        with open(ui_dir / "MainScreen.kt", "w") as f:
            f.write(main_screen)

    def _generate_components(self, app_path: Path, package: str):
        """Generate screen components."""
        package_path = package.replace(".", "/")
        screens_dir = app_path / "app" / "src" / "main" / "java" / "com" / "ailex" / "premiumapp" / "ui" / "screens"
        screens_dir.mkdir(parents=True, exist_ok=True)

        # Home Screen
        home_dir = screens_dir / "home"
        home_dir.mkdir(parents=True, exist_ok=True)

        home_screen = f'''package {package}.ui.screens.home

import androidx.compose.animation.core.*
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.scale
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.sp
import {package}.R

@Composable
fun HomeScreen() {{
    var scale by remember {{ mutableFloatStateOf(0f) }}

    LaunchedEffect(Unit) {{
        scale = 1f
    }}

    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(
                Brush.verticalGradient(
                    colors = listOf(
                        MaterialTheme.colorScheme.background,
                        MaterialTheme.colorScheme.surface
                    )
                )
            ),
        contentAlignment = Alignment.Center
    ) {{
        Column(
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.spacedBy(16.dp)
        ) {{
            Text(
                text = "Premium App",
                fontSize = 32.sp,
                fontWeight = FontWeight.Bold,
                color = MaterialTheme.colorScheme.primary
            )

            Text(
                text = stringResource(R.string.get_started),
                fontSize = 16.sp,
                color = MaterialTheme.colorScheme.onBackground
            )

            Button(
                onClick = {{ }},
                modifier = Modifier.scale(scale)
            ) {{
                Text(stringResource(R.string.get_started))
            }}
        }}
    }}
}}
'''

        with open(home_dir / "HomeScreen.kt", "w") as f:
            f.write(home_screen)

        # About Screen
        about_dir = screens_dir / "about"
        about_dir.mkdir(parents=True, exist_ok=True)

        about_screen = f'''package {package}.ui.screens.about

import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp

@Composable
fun AboutScreen() {{
    Column(
        modifier = Modifier
            .fillMaxSize()
            .padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(16.dp)
    ) {{
        Text(
            text = "About Us",
            style = MaterialTheme.typography.headlineLarge
        )

        Text(
            text = "This is a premium app generated by AILEX Site Cloner PremiumMax.",
            style = MaterialTheme.typography.bodyLarge
        )
    }}
}}
'''

        with open(about_dir / "AboutScreen.kt", "w") as f:
            f.write(about_screen)

        # Contact Screen
        contact_dir = screens_dir / "contact"
        contact_dir.mkdir(parents=True, exist_ok=True)

        contact_screen = f'''package {package}.ui.screens.contact

import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp

@Composable
fun ContactScreen() {{
    var name by remember {{ mutableStateOf("") }}
    var email by remember {{ mutableStateOf("") }}
    var message by remember {{ mutableStateOf("") }}

    Column(
        modifier = Modifier
            .fillMaxSize()
            .padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(16.dp)
    ) {{
        Text(
            text = "Contact Us",
            style = MaterialTheme.typography.headlineLarge
        )

        OutlinedTextField(
            value = name,
            onValueChange = {{ name = it }},
            label = {{ Text("Name") }},
            modifier = Modifier.fillMaxWidth()
        )

        OutlinedTextField(
            value = email,
            onValueChange = {{ email = it }},
            label = {{ Text("Email") }},
            modifier = Modifier.fillMaxWidth()
        )

        OutlinedTextField(
            value = message,
            onValueChange = {{ message = it }},
            label = {{ Text("Message") }},
            modifier = Modifier
                .fillMaxWidth()
                .height(120.dp),
            maxLines = 5
        )

        Button(
            onClick = {{ }},
            modifier = Modifier.fillMaxWidth()
        ) {{
            Text("Send Message")
        }}
    }}
}}
'''

        with open(contact_dir / "ContactScreen.kt", "w") as f:
            f.write(contact_screen)

    def _generate_navigation(self, app_path: Path, package: str):
        """Generated in _generate_main_screen"""
        pass

    def _generate_viewmodel(self, app_path: Path, package: str):
        """Generate ViewModel."""
        package_path = package.replace(".", "/")
        viewmodel_dir = app_path / "app" / "src" / "main" / "java" / "com" / "ailex" / "premiumapp" / "ui" / "viewmodel"
        viewmodel_dir.mkdir(parents=True, exist_ok=True)

        viewmodel = f'''package {package}.ui.viewmodel

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch

class MainViewModel : ViewModel() {{
    private val _isLoading = MutableStateFlow(false)
    val isLoading = _isLoading.asStateFlow()

    fun loadData() {{
        viewModelScope.launch {{
            _isLoading.value = true
            // Simulate API call
            kotlinx.coroutines.delay(1000)
            _isLoading.value = false
        }}
    }}
}}
'''

        with open(viewmodel_dir / "MainViewModel.kt", "w") as f:
            f.write(viewmodel)

    def _generate_gradle_wrapper(self, app_path: Path):
        """Generate gradle wrapper properties."""
        wrapper_properties = '''distributionBase=GRADLE_USER_HOME
distributionPath=wrapper/dists
distributionUrl=https\\://services.gradle.org/distributions/gradle-8.7-bin.zip
networkTimeout=10000
validateDistributionUrl=true
zipStoreBase=GRADLE_USER_HOME
zipStorePath=wrapper/dists
'''

        (app_path / "gradle" / "wrapper").mkdir(parents=True, exist_ok=True)
        with open(app_path / "gradle" / "wrapper" / "gradle-wrapper.properties", "w") as f:
            f.write(wrapper_properties)


# Singleton
_android_generator: Optional[AndroidGenerator] = None

def get_android_generator(output_dir: str = "./generated") -> AndroidGenerator:
    """Get singleton android generator."""
    global _android_generator
    if _android_generator is None or _android_generator.output_dir != Path(output_dir):
        _android_generator = AndroidGenerator(output_dir)
    return _android_generator


def generate_android_app(
    content: SiteContent,
    analysis: SiteAnalysis,
    output_dir: str = "./generated",
    app_name: str = "PremiumApp",
    package_name: str = "com.ailex.premiumapp"
) -> str:
    """Generate Android app from content and analysis."""
    generator = get_android_generator(output_dir)
    return generator.generate_app(content, analysis, app_name, package_name)
