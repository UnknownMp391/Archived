val scala3Version = "3.7.1"
val Http4sVersion = "1.0.0-M44"
val MunitVersion = "0.7.29"
val LogbackVersion = "1.2.6"
val MunitCatsEffectVersion = "1.0.6"

lazy val root = project
	.in(file("."))
	.settings(
		name := "Http4Server",
		version := "0.1.0-SNAPSHOT",

		scalaVersion := scala3Version,

		libraryDependencies += "org.scalameta" %% "munit" % "1.0.0" % Test,
		libraryDependencies ++= Seq(
			"org.http4s"      %% "http4s-ember-server" % Http4sVersion,
			"org.http4s"      %% "http4s-ember-client" % Http4sVersion,
			"org.http4s"      %% "http4s-circe"        % Http4sVersion,
			"org.http4s"      %% "http4s-dsl"          % Http4sVersion,
			"org.scalameta"   %% "munit"               % MunitVersion           % Test,
			"org.typelevel"   %% "munit-cats-effect-3" % MunitCatsEffectVersion % Test,
			"ch.qos.logback"  %  "logback-classic"     % LogbackVersion,
			"org.typelevel" %% "log4cats-slf4j" % "2.6.0",
		),
		Compile / run / fork := true
	)
