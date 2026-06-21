package default

import cats.effect._
import cats.syntax.all._
import com.comcast.ip4s._
import org.http4s._
import org.http4s.dsl.io._
import org.http4s.ember.client.EmberClientBuilder
import org.http4s.ember.server.EmberServerBuilder
import org.http4s.implicits._
import org.http4s.server.middleware.{Logger => MiddleWareLogger}
import org.typelevel.log4cats.slf4j.Slf4jFactory
import org.typelevel.log4cats.{LoggerFactory, Logger}
import org.http4s.ember.client.EmberClientBuilder
import org.http4s.client._
import org.http4s.QueryParamEncoder
import org.http4s.QueryParamDecoder

object DefaultRoutes {
	def getRoutes(logger: Logger[IO], client: Client[IO]): HttpRoutes[IO] = HttpRoutes.of[IO] {
		case req @ GET -> Root => Ok("Hello!")
		case req @ GET -> Root / "proxy" =>
			val maybeTarget = req.params.get("target")
			maybeTarget match {
				case Some(target) => 
					for {
						_ <- logger.info(s"Logger in For")
						resp <- client.expect[String](s"https://$target")
						res <- Ok(resp)
					} yield res
				case None => BadRequest("Missing 'target' query parameter")
			}
	}
}

object Main extends IOApp {

	implicit val loggerFactory: LoggerFactory[IO] = Slf4jFactory.create[IO]

	override def run(args: List[String]): IO[ExitCode] =
		EmberClientBuilder.default[IO].build.use { client =>
			val httpApp = (
				DefaultRoutes.getRoutes(loggerFactory.getLoggerFromName("Default"), client)
			)
			EmberServerBuilder.default[IO]
			.withHost(ipv4"0.0.0.0")
			.withPort(port"8080")
			.withHttpApp(httpApp.orNotFound)
			.build
			.useForever
		}
}


