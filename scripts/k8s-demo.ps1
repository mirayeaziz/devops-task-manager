# Kubernetes demo for screenshots: resources, scaling and self-healing.
$env:Path = "D:\devtools\bin;$env:Path"
$env:MINIKUBE_HOME = 'D:\devtools\minikube'
function Step($n, $text) { Write-Host "`n===== STEP $n : $text =====" -ForegroundColor Cyan }
function Wait-Screenshot($name) { Write-Host "`n>>> Take a screenshot now, save as $name, then press Enter <<<" -ForegroundColor Yellow; Read-Host | Out-Null }

Step 1 "Pods, Services, PV and PVC"
kubectl -n taskmanager get pods,svc -o wide
kubectl get pv
kubectl -n taskmanager get pvc,configmap,secret,hpa
Wait-Screenshot "fig08-k8s-resources.png"

Step 2 "Scaling: backend from 2 to 4 replicas"
kubectl -n taskmanager scale deployment/backend --replicas=4
kubectl -n taskmanager rollout status deployment/backend --timeout=120s
kubectl -n taskmanager get deployment backend
kubectl -n taskmanager get pods -l app=backend
Wait-Screenshot "fig09-k8s-scaling.png"

Step 3 "Self-healing: delete a backend pod, Kubernetes creates a new one"
$pod = kubectl -n taskmanager get pods -l app=backend -o jsonpath='{.items[0].metadata.name}'
Write-Host "Deleting pod: $pod" -ForegroundColor Red
kubectl -n taskmanager delete pod $pod --wait=false
Start-Sleep 3
kubectl -n taskmanager get pods -l app=backend
Write-Host "`nA new pod (AGE a few seconds) replaced the deleted one." -ForegroundColor Green
Start-Sleep 12
kubectl -n taskmanager get pods -l app=backend
Wait-Screenshot "fig10-k8s-self-healing.png"

Step 4 "Scale back to 2 and open the app"
kubectl -n taskmanager scale deployment/backend --replicas=2
Write-Host "Opening the app running on Kubernetes in your browser..." -ForegroundColor Green
Start-Process powershell -ArgumentList '-NoExit','-Command',"`$env:Path='D:\devtools\bin;'+`$env:Path; `$env:MINIKUBE_HOME='D:\devtools\minikube'; minikube service frontend -n taskmanager"
Write-Host "`nScreenshot the browser as fig11-k8s-app.png. Keep that second window open while you use the app." -ForegroundColor Yellow
Write-Host "DONE" -ForegroundColor Green
