echo Prepare
rm -rfv prod
mkdir prod
echo Backend
cp -rv Backend/*.py Backend/pyproject.toml Backend/api Backend/metrics prod/
echo Frontend
pushd frontend
npm run build
popd
cp -rv frontend/dist prod/dist
echo Post
cp -rv ./run.sh ./prod/
